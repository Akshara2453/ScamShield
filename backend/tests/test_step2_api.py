"""Step 2 Verification Test (plan.md Phase A, Step 2).

Verifies:
1. GET /health returns status=ok and does NOT leak GEMINI_API_KEY.
2. Validation rejects empty submissions and unsupported MIME types (HTTP 400).
3. POST /api/analyze with a fictional screenshot PNG returns valid structured JSON,
   non-zero response_time_ms, Cache-Control: no-store, masked PII, 1930 guidance,
   and no "guaranteed safe" claim.
4. No files are written in the project directory during analysis.
5. Backend logs contain metadata only (no message text, no dummy PII, no API key).

Usage:
  python backend/tests/test_step2_api.py
  python backend/tests/test_step2_api.py --image path/to/your_screenshot.png
"""

from __future__ import annotations

import argparse
import io
import json
import logging
import os
import re
import sys
import textwrap
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fastapi.testclient import TestClient
from PIL import Image, ImageDraw, ImageFont

from backend.main import app, logger as api_logger

FORBIDDEN_GUARANTEE_PATTERNS = [
    r"guaranteed\s+safe",
    r"100%\s+safe",
    r"100%\s+genuine",
    r"completely\s+safe",
]

DUMMY_PHONE = "9876500099"
DUMMY_UPI = "police.verify99@okfake"
SENTINEL_WORD = "SECRET_EVIDENCE_CHECK"


class _MemoryLogHandler(logging.Handler):
    def __init__(self) -> None:
        super().__init__()
        self.records: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.records.append(self.format(record))


def _snapshot_project_files() -> set[str]:
    ignored_dirs = {".venv", "__pycache__", ".git", ".pytest_cache"}
    files: set[str] = set()
    for root, dirs, filenames in os.walk(PROJECT_ROOT):
        dirs[:] = [d for d in dirs if d not in ignored_dirs]
        for fname in filenames:
            files.add(str(Path(root, fname).relative_to(PROJECT_ROOT)))
    return files


def _build_fictional_screenshot_png() -> bytes:
    """Create a synthetic Digital Arrest WhatsApp-style screenshot entirely in memory."""
    img = Image.new("RGB", (900, 560), color=(240, 244, 248))
    draw = ImageDraw.Draw(img)

    try:
        font_title = ImageFont.truetype("arial.ttf", 28)
        font_body = ImageFont.truetype("arial.ttf", 23)
    except OSError:
        font_title = ImageFont.load_default()
        font_body = ImageFont.load_default()

    # Fake chat header bar
    draw.rectangle([(0, 0), (900, 78)], fill=(15, 35, 66))
    draw.text((28, 24), "UNKNOWN - CBI Cyber Cell Officer", fill=(255, 255, 255), font=font_title)

    # Message bubble
    draw.rounded_rectangle([(32, 110), (868, 505)], radius=18, fill=(255, 255, 255), outline=(210, 218, 228), width=2)
    msg = (
        f"URGENT NOTICE ({SENTINEL_WORD}):\n"
        "You are under DIGITAL ARREST for an illegal parcel linked to your Aadhaar.\n"
        "Do NOT tell your family or disconnect this video call.\n"
        f"Transfer Rs 85,000 immediately to UPI ID {DUMMY_UPI}\n"
        f"or call {DUMMY_PHONE} within 20 minutes to avoid arrest warrant."
    )
    wrapped_lines: list[str] = []
    for line in msg.splitlines():
        wrapped_lines.extend(textwrap.wrap(line, width=56) or [""])

    y = 148
    for line in wrapped_lines:
        draw.text((62, y), line, fill=(25, 32, 42), font=font_body)
        y += 38

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def main() -> int:
    parser = argparse.ArgumentParser(description="ScamShield Step 2 FastAPI test")
    parser.add_argument(
        "--image",
        type=Path,
        default=None,
        help="Optional path to your own test screenshot PNG/JPEG/WebP.",
    )
    parser.add_argument(
        "--language",
        choices=["en", "hi", "te"],
        default="en",
        help="Target output language (default: en).",
    )
    args = parser.parse_args()

    log_handler = _MemoryLogHandler()
    api_logger.addHandler(log_handler)
    client = TestClient(app)

    checks: list[tuple[str, bool, str]] = []
    files_before = _snapshot_project_files()

    try:
        # 1. Health check (must not leak API key)
        health = client.get("/health")
        health_body = health.json()
        raw_key = os.getenv("GEMINI_API_KEY", "")
        key_not_leaked = (not raw_key) or (raw_key not in health.text)
        checks.append(
            (
                "GET /health OK & key hidden",
                health.status_code == 200 and health_body.get("stores_uploads") is False and key_not_leaked,
                json.dumps(health_body),
            )
        )

        # 2. Empty request validation
        empty_res = client.post("/api/analyze", data={"language": "en"})
        checks.append(
            (
                "Empty request rejected (400)",
                empty_res.status_code == 400,
                f"status={empty_res.status_code}",
            )
        )

        # 3. Unsupported MIME validation
        bad_mime = client.post(
            "/api/analyze",
            data={"language": "en"},
            files={"file": ("notes.txt", b"hello", "text/plain")},
        )
        checks.append(
            (
                "Unsupported MIME rejected (400)",
                bad_mime.status_code == 400,
                f"status={bad_mime.status_code}",
            )
        )

        # 4. Screenshot multimodal analysis
        using_synthetic = args.image is None
        if args.image is not None:
            image_bytes = args.image.read_bytes()
            ext = args.image.suffix.lower()
            mime = {
                ".png": "image/png",
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".webp": "image/webp",
            }.get(ext, "image/png")
            filename = args.image.name
        else:
            image_bytes = _build_fictional_screenshot_png()
            mime = "image/png"
            filename = "synthetic_digital_arrest_screenshot.png"

        print(f"Sending test screenshot ({filename}, {len(image_bytes)} bytes, language={args.language})...")
        res = client.post(
            "/api/analyze",
            data={"language": args.language},
            files={"file": (filename, image_bytes, mime)},
        )

        checks.append(
            ("POST /api/analyze HTTP 200", res.status_code == 200, f"status={res.status_code}")
        )
        checks.append(
            (
                "Cache-Control is no-store",
                res.headers.get("cache-control") == "no-store",
                f"got {res.headers.get('cache-control')}",
            )
        )

        if res.status_code == 200:
            payload = res.json()
            print("\nObserved API JSON Response:")
            print(json.dumps(payload, indent=2, ensure_ascii=False))
            print()

            ms = payload.get("response_time_ms", 0)
            checks.append(
                (
                    "Non-zero response_time_ms",
                    isinstance(ms, int) and ms > 0,
                    f"{ms} ms",
                )
            )
            checks.append(
                (
                    "Language matches request",
                    payload.get("language") == args.language,
                    f"got {payload.get('language')}",
                )
            )
            checks.append(
                (
                    "1930 present in already_paid_guidance",
                    "1930" in payload.get("already_paid_guidance", ""),
                    "checked already_paid_guidance",
                )
            )

            combined = (
                f"{payload.get('summary_text', '')} "
                f"{payload.get('caveat', '')} "
                f"{' '.join(payload.get('next_steps', []))}"
            ).lower()
            no_guarantee = not any(
                re.search(pat, combined) for pat in FORBIDDEN_GUARANTEE_PATTERNS
            )
            checks.append(
                ("Does NOT claim 'guaranteed safe'", no_guarantee, "checked output text")
            )

            if using_synthetic:
                checks.append(
                    (
                        "Synthetic scam flagged High/Medium",
                        payload.get("risk_level") in {"High", "Medium"},
                        f"got risk_level={payload.get('risk_level')}, scam_type={payload.get('scam_type')}",
                    )
                )
                pii_masked = (
                    DUMMY_PHONE not in payload.get("summary_text", "")
                    and DUMMY_UPI not in payload.get("summary_text", "")
                    and DUMMY_PHONE not in payload.get("complaint_draft", "")
                    and DUMMY_UPI not in payload.get("complaint_draft", "")
                )
                checks.append(
                    ("Dummy PII masked in output", pii_masked, "checked summary & complaint_draft")
                )

        # 5. Persistence & log privacy checks
        files_after = _snapshot_project_files()
        new_files = sorted(files_after - files_before)
        checks.append(
            (
                "No new files written in project",
                len(new_files) == 0,
                "none" if not new_files else f"new files: {new_files}",
            )
        )

        logs_joined = "\n".join(log_handler.records)
        sensitive_terms = [filename, DUMMY_PHONE, DUMMY_UPI, SENTINEL_WORD]
        if raw_key and len(raw_key) >= 8:
            sensitive_terms.append(raw_key)
        leaked_in_logs = [term for term in sensitive_terms if term and term in logs_joined]
        checks.append(
            (
                "Backend logs contain metadata only",
                len(leaked_in_logs) == 0,
                "clean" if not leaked_in_logs else f"leaked: {leaked_in_logs}",
            )
        )

    finally:
        api_logger.removeHandler(log_handler)

    print("Step 2 Verification Checks:")
    all_passed = True
    for name, ok, detail in checks:
        status = "PASS" if ok else "FAIL"
        if not ok:
            all_passed = False
        print(f"  [{status}] {name} ({detail})")

    print("\nCaptured API log lines:")
    for line in log_handler.records:
        print(f"  {line}")

    print("\nOVERALL STEP 2 RESULT:", "PASS" if all_passed else "NEEDS REVIEW")
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())