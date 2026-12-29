"""Stateless Google Cloud Text-to-Speech helper for ScamShield (Step 5).

Supports:
1. Server-side Cloud TTS API key via GOOGLE_CLOUD_TTS_API_KEY (sent in X-Goog-Api-Key header).
2. Google Cloud Application Default Credentials / service account via google-cloud-texttospeech
   (used automatically on Cloud Run or with GOOGLE_APPLICATION_CREDENTIALS / gcloud ADC).

Never writes audio to disk or logs spoken text.
"""

from __future__ import annotations

import base64
import json
import os
import time
import urllib.error
import urllib.request

from backend.ai.schema import LanguageCode

BCP47_BY_LANGUAGE: dict[LanguageCode, str] = {
    "en": "en-IN",
    "hi": "hi-IN",
    "te": "te-IN",
}

VOICE_ENV_BY_LANGUAGE: dict[LanguageCode, str] = {
    "en": "CLOUD_TTS_VOICE_EN",
    "hi": "CLOUD_TTS_VOICE_HI",
    "te": "CLOUD_TTS_VOICE_TE",
}

CLOUD_TTS_REST_ENDPOINT = "https://texttospeech.googleapis.com/v1/text:synthesize"
SPEAKING_RATE = 0.95


class TTSNotConfiguredError(RuntimeError):
    """Raised when Cloud Text-to-Speech credentials are not available on the server."""


class TTSUpstreamError(RuntimeError):
    """Raised when Cloud Text-to-Speech fails or returns empty audio."""


def _synthesize_via_rest_api_key(
    *,
    text: str,
    bcp47: str,
    voice_name: str | None,
    api_key: str,
) -> bytes:
    voice_obj: dict[str, str] = {
        "languageCode": bcp47,
        "ssmlGender": "FEMALE",
    }
    if voice_name:
        voice_obj["name"] = voice_name

    body = json.dumps(
        {
            "input": {"text": text},
            "voice": voice_obj,
            "audioConfig": {
                "audioEncoding": "MP3",
                "speakingRate": SPEAKING_RATE,
            },
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        CLOUD_TTS_REST_ENDPOINT,
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "X-Goog-Api-Key": api_key,
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403):
            raise TTSNotConfiguredError(
                "Cloud Text-to-Speech rejected the configured server credentials."
            ) from exc
        raise TTSUpstreamError(f"Cloud TTS HTTP {exc.code}") from exc
    except Exception as exc:
        raise TTSUpstreamError("Cloud TTS request failed.") from exc

    audio_b64 = payload.get("audioContent")
    if not audio_b64:
        raise TTSUpstreamError("Cloud TTS returned empty audio.")
    return base64.b64decode(audio_b64)


def _synthesize_via_sdk(
    *,
    text: str,
    bcp47: str,
    voice_name: str | None,
) -> bytes:
    try:
        from google.auth.exceptions import DefaultCredentialsError
        from google.cloud import texttospeech
    except ImportError as exc:
        raise TTSNotConfiguredError(
            "google-cloud-texttospeech is not installed on the server."
        ) from exc

    try:
        client = texttospeech.TextToSpeechClient()
    except DefaultCredentialsError as exc:
        raise TTSNotConfiguredError(
            "Cloud Text-to-Speech credentials are not configured on the server."
        ) from exc

    synthesis_input = texttospeech.SynthesisInput(text=text)
    voice_kwargs: dict[str, object] = {
        "language_code": bcp47,
        "ssml_gender": texttospeech.SsmlVoiceGender.FEMALE,
    }
    if voice_name:
        voice_kwargs["name"] = voice_name

    voice = texttospeech.VoiceSelectionParams(**voice_kwargs)
    audio_config = texttospeech.AudioConfig(
        audio_encoding=texttospeech.AudioEncoding.MP3,
        speaking_rate=SPEAKING_RATE,
    )

    try:
        response = client.synthesize_speech(
            input=synthesis_input,
            voice=voice,
            audio_config=audio_config,
        )
    except Exception as exc:
        raise TTSUpstreamError(type(exc).__name__) from exc

    if not response.audio_content:
        raise TTSUpstreamError("Cloud TTS returned empty audio.")
    return bytes(response.audio_content)


def synthesize_summary_speech(
    *,
    text: str,
    language: LanguageCode,
) -> tuple[bytes, int]:
    """Synthesize MP3 audio strictly in memory via Google Cloud Text-to-Speech."""
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Text for speech synthesis cannot be empty.")

    bcp47 = BCP47_BY_LANGUAGE[language]
    voice_name = os.getenv(VOICE_ENV_BY_LANGUAGE[language], "").strip() or None
    rest_api_key = os.getenv("GOOGLE_CLOUD_TTS_API_KEY", "").strip()

    started = time.perf_counter()
    if rest_api_key:
        audio_bytes = _synthesize_via_rest_api_key(
            text=cleaned,
            bcp47=bcp47,
            voice_name=voice_name,
            api_key=rest_api_key,
        )
    else:
        audio_bytes = _synthesize_via_sdk(
            text=cleaned,
            bcp47=bcp47,
            voice_name=voice_name,
        )

    elapsed_ms = max(1, int((time.perf_counter() - started) * 1000))
    return audio_bytes, elapsed_ms