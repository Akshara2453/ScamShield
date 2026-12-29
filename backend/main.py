"""Stateless FastAPI backend for ScamShield (Steps 2, 5, 7 & 8 of plan.md).

Design rules:
- All API keys and GCP credentials stay strictly on the server.
- Zero upload persistence: text, screenshots, voice notes, and TTS audio are processed
  in memory and never written to disk, database, or logs.
- Calls gemini-helium (/api/analyze), optional Google Safe Browsing URL check,
  optional Sensitive Data Protection (SDP) masking over results & complaint draft,
  and on-demand Google Cloud Text-to-Speech (/api/tts).
"""

from __future__ import annotations

import logging
import time
from typing import Literal

from fastapi import FastAPI, File, Form, HTTPException, Response, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.ai.analyzer import MODEL_NAME, analyze_evidence
from backend.ai.schema import RedFlag, ScamAnalysisResult
from backend.config import (
    ALLOWED_MEDIA_MIME_TYPES,
    MAX_TEXT_CHARS,
    MAX_TTS_CHARS,
    MAX_UPLOAD_BYTES,
    MAX_UPLOAD_MB,
    get_allowed_origins,
    is_api_key_configured,
    is_safe_browsing_configured,
    is_sdp_configured,
    is_tts_configured,
    normalize_mime_type,
)
from backend.trust.safe_browsing import (
    UrlCheckSummary,
    check_urls_safe_browsing,
    extract_urls,
)
from backend.trust.sdp import PiiMaskingSummary, mask_sensitive_texts
from backend.voice.tts import (
    TTSNotConfiguredError,
    TTSUpstreamError,
    synthesize_summary_speech,
)

logger = logging.getLogger("scamshield.api")
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s")
    )
    logger.addHandler(handler)
logger.setLevel(logging.INFO)
logger.propagate = False

VALID_LANGUAGES = {"en", "hi", "te"}

SAFE_BROWSING_FLAG_REASON: dict[str, str] = {
    "en": "Google Safe Browsing flagged this link as a known unsafe site ({threats}). Do not open it.",
    "hi": "Google Safe Browsing ने इस लिंक को ज्ञात असुरक्षित वेबसाइट ({threats}) के रूप में चिह्नित किया है। इसे न खोलें।",
    "te": "Google Safe Browsing ఈ లింక్‌ను ప్రమాదకరమైన వెబ్‌సైట్‌గా ({threats}) గుర్తించింది. దీనిని తెరవకండి.",
}


class AnalyzeResponse(ScamAnalysisResult):
    response_time_ms: int = Field(
        ge=1,
        description="Observed server-side elapsed time in milliseconds for this check.",
    )
    url_checks: UrlCheckSummary = Field(
        default_factory=UrlCheckSummary,
        description="Optional Google Safe Browsing lookup summary for extracted URLs.",
    )
    pii_masking: PiiMaskingSummary = Field(
        default_factory=PiiMaskingSummary,
        description="Sensitive Data Protection masking status applied to displayed results and complaint draft.",
    )


class TTSRequest(BaseModel):
    text: str
    language: str = "en"


def _merge_safe_browsing_into_result(
    result: ScamAnalysisResult,
    url_checks: UrlCheckSummary,
    language: Literal["en", "hi", "te"],
) -> ScamAnalysisResult:
    """Merge flagged Safe Browsing matches into the risk verdict without weakening warnings."""
    if url_checks.status != "checked" or not url_checks.flagged_urls:
        return result

    updated_red_flags = list(result.red_flags)
    existing_evidence = " ".join(rf.evidence for rf in updated_red_flags)
    reason_template = SAFE_BROWSING_FLAG_REASON[language]

    new_flags: list[RedFlag] = []
    for item in url_checks.flagged_urls:
        if item.url in existing_evidence:
            continue
        threats_label = ", ".join(item.threat_types) if item.threat_types else "UNSAFE"
        new_flags.append(
            RedFlag(
                signal="Suspicious Link",
                evidence=item.url,
                why_it_matters=reason_template.format(threats=threats_label),
            )
        )

    merged_scam_type = (
        "Other" if result.scam_type == "None Detected" else result.scam_type
    )

    return result.model_copy(
        update={
            "risk_level": "High",
            "scam_type": merged_scam_type,
            "red_flags": new_flags + updated_red_flags,
        }
    )


def _apply_sdp_masking(
    result: ScamAnalysisResult,
) -> tuple[ScamAnalysisResult, PiiMaskingSummary]:
    """Mask personal data across summary_text, complaint_draft, red_flags, and next_steps."""
    batch: list[str] = [result.summary_text, result.complaint_draft]
    for rf in result.red_flags:
        batch.append(rf.evidence)
        batch.append(rf.why_it_matters)
    batch.extend(result.next_steps)

    masked_batch, sdp_summary = mask_sensitive_texts(batch)

    idx = 0
    masked_summary = masked_batch[idx]
    idx += 1
    masked_draft = masked_batch[idx]
    idx += 1

    masked_flags: list[RedFlag] = []
    for rf in result.red_flags:
        ev = masked_batch[idx]
        why = masked_batch[idx + 1]
        idx += 2
        masked_flags.append(
            RedFlag(signal=rf.signal, evidence=ev, why_it_matters=why)
        )

    masked_steps = masked_batch[idx : idx + len(result.next_steps)]

    updated = result.model_copy(
        update={
            "summary_text": masked_summary,
            "complaint_draft": masked_draft,
            "red_flags": masked_flags,
            "next_steps": masked_steps,
        }
    )
    return updated, sdp_summary


app = FastAPI(
    title="ScamShield API",
    description=(
        "Stateless financial-fraud risk-indicator API. "
        "Treats uploads as untrusted evidence and stores no user submissions."
    ),
    version="0.8.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_allowed_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
    expose_headers=["X-Response-Time-Ms"],
)


@app.get("/health")
async def health_check(response: Response) -> dict[str, object]:
    """Liveness check. Never exposes any API keys or credential paths."""
    response.headers["Cache-Control"] = "no-store"
    return {
        "status": "ok",
        "model": MODEL_NAME,
        "api_key_configured": is_api_key_configured(),
        "tts_configured": is_tts_configured(),
        "safe_browsing_configured": is_safe_browsing_configured(),
        "sdp_configured": is_sdp_configured(),
        "stores_uploads": False,
    }


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze_submission(
    response: Response,
    language: str = Form(default="en"),
    text: str | None = Form(default=None),
    file: UploadFile | None = File(default=None),
) -> AnalyzeResponse:
    """Analyze text, screenshot (image), or voice note (audio) strictly in memory."""
    req_start = time.perf_counter()
    response.headers["Cache-Control"] = "no-store"

    # 1. Validate language code
    lang = language.strip().lower()
    if lang not in VALID_LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported language. Choose 'en', 'hi', or 'te'.",
        )
    typed_lang: Literal["en", "hi", "te"] = lang  # type: ignore[assignment]

    # 2. Validate optional text input (never logged)
    cleaned_text = text.strip() if text else None
    if cleaned_text == "":
        cleaned_text = None
    if cleaned_text and len(cleaned_text) > MAX_TEXT_CHARS:
        raise HTTPException(
            status_code=400,
            detail=f"Text message is too long (max {MAX_TEXT_CHARS} characters).",
        )

    # 3. Read optional media strictly in memory (never written to disk or logged)
    media_bytes: bytes | None = None
    media_mime: str | None = None
    if file is not None:
        try:
            media_mime = normalize_mime_type(file.content_type)
            if not media_mime or media_mime not in ALLOWED_MEDIA_MIME_TYPES:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Unsupported file type. Upload a PNG, JPEG, or WebP screenshot, "
                        "or an MP3, WAV, OGG, WebM, M4A/MP4, or AAC voice note."
                    ),
                )

            raw = await file.read(MAX_UPLOAD_BYTES + 1)
            if len(raw) == 0:
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded file is empty.",
                )
            if len(raw) > MAX_UPLOAD_BYTES:
                raise HTTPException(
                    status_code=413,
                    detail=f"Uploaded file exceeds {MAX_UPLOAD_MB} MB limit.",
                )
            media_bytes = raw
        finally:
            await file.close()

    if not cleaned_text and media_bytes is None:
        raise HTTPException(
            status_code=400,
            detail="Please provide a message, screenshot, or voice note to check.",
        )

    if not is_api_key_configured():
        logger.error("event=analyze_error reason=missing_api_key")
        raise HTTPException(
            status_code=503,
            detail="Server AI service is not configured.",
        )

    # Extract URLs from raw text before calling Gemini (never logged)
    input_urls = extract_urls(cleaned_text)

    # 4. Call gemini-helium in a threadpool so async workers remain non-blocking
    try:
        result, _ = await run_in_threadpool(
            analyze_evidence,
            language=typed_lang,
            text_evidence=cleaned_text,
            media_bytes=media_bytes,
            media_mime_type=media_mime,
        )
    except ValueError as exc:
        logger.warning(
            "event=analyze_error reason=invalid_input type=%s", type(exc).__name__
        )
        raise HTTPException(
            status_code=400, detail="Invalid input for analysis."
        ) from exc
    except Exception as exc:
        logger.error(
            "event=analyze_error reason=upstream_failure type=%s", type(exc).__name__
        )
        raise HTTPException(
            status_code=502,
            detail="Could not complete the risk check right now. Please try again.",
        ) from exc
    finally:
        media_bytes = None
        cleaned_text = None

    # 5. Optional Safe Browsing check over URLs from input + media evidence
    evidence_urls = [rf.evidence for rf in result.red_flags]
    all_urls = extract_urls(*input_urls, *evidence_urls)
    url_checks = await run_in_threadpool(check_urls_safe_browsing, all_urls)
    result = _merge_safe_browsing_into_result(result, url_checks, typed_lang)

    # 6. Optional Sensitive Data Protection (SDP) masking on displayed results & complaint draft
    result, sdp_summary = await run_in_threadpool(_apply_sdp_masking, result)

    elapsed_ms = max(1, int((time.perf_counter() - req_start) * 1000))

    # Metadata-only log line: zero message text, zero URLs, zero PII, zero keys
    logger.info(
        "event=analyze_complete language=%s has_text=%s has_media=%s media_mime=%s risk_level=%s sb_status=%s urls_checked=%d urls_flagged=%d sdp_provider=%s sdp_masked=%d response_time_ms=%d",
        typed_lang,
        bool(text and text.strip()),
        file is not None,
        media_mime or "none",
        result.risk_level,
        url_checks.status,
        url_checks.checked_count,
        len(url_checks.flagged_urls),
        sdp_summary.provider,
        sdp_summary.masked_items_count,
        elapsed_ms,
    )

    return AnalyzeResponse(
        **result.model_dump(),
        response_time_ms=elapsed_ms,
        url_checks=url_checks,
        pii_masking=sdp_summary,
    )


@app.post("/api/tts")
async def synthesize_voice(payload: TTSRequest) -> Response:
    """Generate on-demand spoken MP3 audio via Cloud Text-to-Speech.

    Triggered only when the user taps Listen in the UI. Stateless; zero storage.
    """
    req_start = time.perf_counter()

    lang = payload.language.strip().lower()
    if lang not in VALID_LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported language. Choose 'en', 'hi', or 'te'.",
        )
    typed_lang: Literal["en", "hi", "te"] = lang  # type: ignore[assignment]

    cleaned_text = payload.text.strip()
    if not cleaned_text:
        raise HTTPException(
            status_code=400,
            detail="Summary text is required for voice playback.",
        )
    if len(cleaned_text) > MAX_TTS_CHARS:
        raise HTTPException(
            status_code=400,
            detail=f"Text exceeds {MAX_TTS_CHARS} characters for voice playback.",
        )

    try:
        audio_bytes, _ = await run_in_threadpool(
            synthesize_summary_speech,
            text=cleaned_text,
            language=typed_lang,
        )
    except TTSNotConfiguredError as exc:
        logger.error("event=tts_error reason=not_configured")
        raise HTTPException(
            status_code=503,
            detail=(
                "Cloud Text-to-Speech is not configured on the server. "
                "Set GOOGLE_APPLICATION_CREDENTIALS (or gcloud ADC) or GOOGLE_CLOUD_TTS_API_KEY."
            ),
        ) from exc
    except TTSUpstreamError as exc:
        logger.error("event=tts_error reason=upstream_failure")
        raise HTTPException(
            status_code=502,
            detail="Could not generate voice audio right now. Please try again.",
        ) from exc

    elapsed_ms = max(1, int((time.perf_counter() - req_start) * 1000))

    logger.info(
        "event=tts_complete language=%s char_count=%d audio_bytes=%d response_time_ms=%d",
        typed_lang,
        len(cleaned_text),
        len(audio_bytes),
        elapsed_ms,
    )

    return Response(
        content=audio_bytes,
        media_type="audio/mpeg",
        headers={
            "Cache-Control": "no-store",
            "X-Response-Time-Ms": str(elapsed_ms),
        },
    )