"""Server-side runtime configuration for ScamShield FastAPI backend."""

from __future__ import annotations

import os
from dotenv import load_dotenv

load_dotenv()

DEFAULT_ALLOWED_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173"

MAX_TEXT_CHARS = 8000
MAX_TTS_CHARS = 1500
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "10"))
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024

MIME_ALIASES: dict[str, str] = {
    "image/jpg": "image/jpeg",
    "audio/mp3": "audio/mpeg",
    "audio/m4a": "audio/mp4",
    "audio/x-m4a": "audio/mp4",
    "audio/x-wav": "audio/wav",
}

ALLOWED_MEDIA_MIME_TYPES: frozenset[str] = frozenset(
    {
        # Screenshots / images
        "image/png",
        "image/jpeg",
        "image/webp",
        # Voice notes / audio
        "audio/mpeg",
        "audio/wav",
        "audio/ogg",
        "audio/webm",
        "audio/mp4",
        "audio/aac",
    }
)


def get_allowed_origins() -> list[str]:
    raw = os.getenv("ALLOWED_ORIGINS", DEFAULT_ALLOWED_ORIGINS)
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


def normalize_mime_type(raw_mime: str | None) -> str | None:
    if not raw_mime:
        return None
    cleaned = raw_mime.split(";", 1)[0].strip().lower()
    return MIME_ALIASES.get(cleaned, cleaned)


def is_api_key_configured() -> bool:
    """Check presence of GEMINI_API_KEY without returning or logging its value."""
    return bool(os.getenv("GEMINI_API_KEY"))


def is_tts_configured() -> bool:
    """Check whether Cloud Text-to-Speech credentials appear configured on the server."""
    if os.getenv("GOOGLE_CLOUD_TTS_API_KEY"):
        return True
    creds_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if creds_path and os.path.isfile(creds_path):
        return True
    # Also true when running on Cloud Run or local `gcloud auth application-default login`
    if os.getenv("K_SERVICE"):
        return True
    try:
        import google.auth

        google.auth.default()
        return True
    except Exception:
        return False

def is_safe_browsing_configured() -> bool:
    """Check presence of SAFE_BROWSING_API_KEY without returning or logging its value."""
    return bool(os.getenv("SAFE_BROWSING_API_KEY", "").strip())

def get_gcp_project_id() -> str | None:
    """Return configured GCP project ID for Cloud SDP / GCP services, if set."""
    for env_name in ("GCP_PROJECT_ID", "GOOGLE_CLOUD_PROJECT"):
        val = os.getenv(env_name, "").strip()
        if val:
            return val
    return None


def is_sdp_configured() -> bool:
    """Check whether Google Cloud SDP (DLP) project & credentials appear configured."""
    if not get_gcp_project_id():
        return False
    creds_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if creds_path and os.path.isfile(creds_path):
        return True
    if os.getenv("K_SERVICE"):
        return True
    try:
        import google.auth

        google.auth.default()
        return True
    except Exception:
        return False