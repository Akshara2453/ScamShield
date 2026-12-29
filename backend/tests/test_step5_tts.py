"""Step 5 Verification Test (plan.md Phase A, Step 5).

Verifies:
1. POST /api/tts rejects invalid language, empty text, and oversized text (HTTP 400).
2. POST /api/tts returns playable MP3 audio (audio/mpeg), Cache-Control: no-store,
   and non-zero X-Response-Time-Ms for Telugu (te), Hindi (hi), and English (en).
3. Zero files are written in the project directory during synthesis.
4. Backend logs contain metadata only (no spoken text, no API keys).
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fastapi.testclient import TestClient

from backend.main import app, logger as api_logger

SENTINEL_TEXT = "TTS_SENTINEL_CHECK"

TTS_SAMPLES = [
    (
        "te",
        f"ఈ సందేశంలో మోసపు సంకేతాలు ఉన్నాయి. దయచేసి డబ్బు పంపకండి. ({SENTINEL_TEXT})",
    ),
    (
        "hi",
        f"इस संदेश में धोखाधड़ी के संकेत हैं। कृपया अभी कोई भुगतान न करें। ({SENTINEL_TEXT})",
    ),
    (
        "en",
        f"Risk indicators were detected in this message. Please pause and verify officially. ({SENTINEL_TEXT})",
    ),
]


class _MemoryLogHandler(logging.Handler):
    def __init__(self) -> None:
        super().__init__()
        self.records: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.records.append(self.format(record))


def _snapshot_project_files() -> set[str]:
    ignored_dirs = {".venv", "__pycache__", ".git", ".pytest_cache", "node_modules"}
    files: set[str] = set()
    for root, dirs, filenames in os.walk(PROJECT_ROOT):
        dirs[:] = [d for d in dirs if d not in ignored_dirs]
        for fname in filenames:
            files.add(str(Path(root, fname).relative_to(PROJECT_ROOT)))
    return files


def main() -> int:
    log_handler = _MemoryLogHandler()
    api_logger.addHandler(log_handler)
    client = TestClient(app)

    checks: list[tuple[str, bool, str]] = []
    files_before = _snapshot_project_files()

    try:
        # 1. Validation checks
        bad_lang = client.post("/api/tts", json={"text": "hello", "language": "fr"})
        checks.append(
            ("Invalid language rejected (400)", bad_lang.status_code == 400, f"status={bad_lang.status_code}")
        )

        empty_text = client.post("/api/tts", json={"text": "   ", "language": "en"})
        checks.append(
            ("Empty text rejected (400)", empty_text.status_code == 400, f"status={empty_text.status_code}")
        )

        too_long = client.post("/api/tts", json={"text": "a" * 1600, "language": "en"})
        checks.append(
            ("Oversized text rejected (400)", too_long.status_code == 400, f"status={too_long.status_code}")
        )

        # 2. Synthesize Telugu, Hindi, and English
        for lang, sample_text in TTS_SAMPLES:
            res = client.post("/api/tts", json={"text": sample_text, "language": lang})
            if res.status_code == 503:
                checks.append(
                    (
                        f"POST /api/tts ({lang}) Cloud TTS configured",
                        False,
                        res.json().get("detail", "503 Service Unavailable"),
                    )
                )
                continue

            is_mp3 = res.headers.get("content-type", "").startswith("audio/mpeg")
            no_store = res.headers.get("cache-control") == "no-store"
            ms_hdr = int(res.headers.get("x-response-time-ms", "0") or "0")
            audio_len = len(res.content)
            checks.append(
                (
                    f"POST /api/tts ({lang}) MP3 returned",
                    res.status_code == 200 and is_mp3 and no_store and audio_len > 500 and ms_hdr > 0,
                    f"status={res.status_code}, bytes={audio_len}, time={ms_hdr} ms, no-store={no_store}",
                )
            )

        # 3. Zero-storage & log-privacy checks
        files_after = _snapshot_project_files()
        new_files = sorted(files_after - files_before)
        checks.append(
            (
                "No files written to disk",
                len(new_files) == 0,
                "none" if not new_files else f"new: {new_files}",
            )
        )

        logs_joined = "\n".join(log_handler.records)
        tts_key = os.getenv("GOOGLE_CLOUD_TTS_API_KEY", "")
        leaked = [
            term
            for term in [SENTINEL_TEXT, tts_key if len(tts_key) >= 8 else ""]
            if term and term in logs_joined
        ]
        checks.append(
            (
                "Backend logs contain metadata only",
                len(leaked) == 0,
                "clean" if not leaked else f"leaked: {leaked}",
            )
        )
    finally:
        api_logger.removeHandler(log_handler)

    print("Step 5 TTS Verification Checks:")
    all_passed = True
    for name, ok, detail in checks:
        if not ok:
            all_passed = False
        print(f"  [{'PASS' if ok else 'FAIL'}] {name} ({detail})")

    print("\nCaptured API log lines:")
    for line in log_handler.records:
        print(f"  {line}")

    print("\nOVERALL STEP 5 BACKEND RESULT:", "PASS" if all_passed else "NEEDS REVIEW")
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())