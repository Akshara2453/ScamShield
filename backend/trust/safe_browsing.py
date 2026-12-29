"""Google Safe Browsing API v4 Lookup helper for ScamShield (Step 7).

Security & privacy rules:
- SAFE_BROWSING_API_KEY stays strictly on the server (sent via X-Goog-Api-Key header,
  never in the query string and never exposed to the browser).
- Our server NEVER visits or fetches untrusted URLs (prevents SSRF).
- Graceful degradation: if not configured or unreachable, returns status="disabled"/"error"
  so the core Gemini verdict is never blocked.
- Never logs raw URLs or API keys.
- Never frames zero matches as "guaranteed safe" (new phishing links may not be listed).
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from typing import Literal

from pydantic import BaseModel, Field

SAFE_BROWSING_ENDPOINT = "https://safebrowsing.googleapis.com/v4/threatMatches:find"
MAX_URLS_PER_CHECK = 20
REQUEST_TIMEOUT_SEC = 8

# Match explicit http/https URLs (stops before whitespace, quotes, angle brackets, or common delimiters)
_URL_REGEX = re.compile(r"https?://[^\s<>\"'\]\[(){}|\\^`]+", re.IGNORECASE)
_TRAILING_PUNCT = ".,;:!?)]}>'\""

THREAT_TYPES = [
    "MALWARE",
    "SOCIAL_ENGINEERING",
    "UNWANTED_SOFTWARE",
    "POTENTIALLY_HARMFUL_APPLICATION",
]


class FlaggedUrl(BaseModel):
    url: str
    threat_types: list[str] = Field(default_factory=list)


class UrlCheckSummary(BaseModel):
    status: Literal["no_urls", "checked", "disabled", "error"] = "no_urls"
    checked_count: int = 0
    flagged_urls: list[FlaggedUrl] = Field(default_factory=list)


def extract_urls(*texts: str | None) -> list[str]:
    """Extract unique http/https URLs in order of appearance, capped at MAX_URLS_PER_CHECK."""
    seen: set[str] = set()
    urls: list[str] = []

    for chunk in texts:
        if not chunk:
            continue
        for match in _URL_REGEX.findall(chunk):
            cleaned = match.rstrip(_TRAILING_PUNCT)
            # Basic sanity check: must have at least a host with a dot or localhost
            without_scheme = re.sub(r"^https?://", "", cleaned, flags=re.IGNORECASE)
            host = without_scheme.split("/", 1)[0].split("?", 1)[0]
            if not host or ("." not in host and host.lower() != "localhost"):
                continue
            if cleaned not in seen:
                seen.add(cleaned)
                urls.append(cleaned)
                if len(urls) >= MAX_URLS_PER_CHECK:
                    return urls

    return urls


def check_urls_safe_browsing(urls: list[str]) -> UrlCheckSummary:
    """Check extracted URLs against Google Safe Browsing API v4 threatMatches:find."""
    if not urls:
        return UrlCheckSummary(status="no_urls", checked_count=0, flagged_urls=[])

    api_key = os.getenv("SAFE_BROWSING_API_KEY", "").strip()
    if not api_key:
        return UrlCheckSummary(
            status="disabled",
            checked_count=len(urls),
            flagged_urls=[],
        )

    body = json.dumps(
        {
            "client": {
                "clientId": "scamshield-in",
                "clientVersion": "0.7.0",
            },
            "threatInfo": {
                "threatTypes": THREAT_TYPES,
                "platformTypes": ["ANY_PLATFORM"],
                "threatEntryTypes": ["URL"],
                "threatEntries": [{"url": u} for u in urls],
            },
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        SAFE_BROWSING_ENDPOINT,
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "X-Goog-Api-Key": api_key,
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT_SEC) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError):
        return UrlCheckSummary(
            status="error",
            checked_count=len(urls),
            flagged_urls=[],
        )

    matches = payload.get("matches") or []
    grouped: dict[str, list[str]] = {}
    for match in matches:
        threat_entry = match.get("threat") or {}
        matched_url = threat_entry.get("url")
        threat_type = match.get("threatType")
        if not matched_url or not threat_type:
            continue
        threats = grouped.setdefault(matched_url, [])
        if threat_type not in threats:
            threats.append(threat_type)

    flagged = [
        FlaggedUrl(url=url, threat_types=types) for url, types in grouped.items()
    ]
    return UrlCheckSummary(
        status="checked",
        checked_count=len(urls),
        flagged_urls=flagged,
    )