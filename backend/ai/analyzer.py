"""Server-side Gemini API caller for ScamShield (model: gemini-helium).

Stateless by design: never writes user uploads or message contents to disk or DB.
The GEMINI_API_KEY stays strictly on the server.
"""

from __future__ import annotations

import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

from backend.ai.prompt import SYSTEM_PROMPT, build_user_prompt
from backend.ai.schema import LanguageCode, ScamAnalysisResult

MODEL_NAME = "gemini-helium"


def _get_client() -> genai.Client:
    """Initialize server-side Gemini client from environment variables."""
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set in the server environment. "
            "Copy .env.example to .env and set your server-side API key."
        )
    return genai.Client(api_key=api_key)


def analyze_evidence(
    *,
    language: LanguageCode,
    text_evidence: str | None = None,
    media_bytes: bytes | None = None,
    media_mime_type: str | None = None,
) -> tuple[ScamAnalysisResult, int]:
    """Send untrusted evidence in-memory to gemini-helium and return validated JSON + ms."""
    if not text_evidence and not media_bytes:
        raise ValueError("Provide text_evidence, media_bytes, or both.")
    if media_bytes and not media_mime_type:
        raise ValueError("media_mime_type is required when media_bytes is provided.")

    client = _get_client()
    user_prompt = build_user_prompt(
        language=language,
        text_evidence=text_evidence,
        has_media=bool(media_bytes),
    )

    contents: list[object] = [user_prompt]
    if media_bytes and media_mime_type:
        contents.append(
            types.Part.from_bytes(data=media_bytes, mime_type=media_mime_type)
        )

    start = time.perf_counter()
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            response_mime_type="application/json",
            response_schema=ScamAnalysisResult,
            temperature=0.1,
        ),
    )
    elapsed_ms = int((time.perf_counter() - start) * 1000)

    if not response.text:
        raise RuntimeError("Empty response received from Gemini API.")

    result = ScamAnalysisResult.model_validate_json(response.text)
    return result, elapsed_ms