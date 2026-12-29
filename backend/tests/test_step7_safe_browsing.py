"""Step 7 Verification Test (plan.md Phase C, Step 7 — Safe Browsing API).

Verifies:
1. extract_urls strips trailing punctuation and deduplicates URLs cleanly.
2. POST /api/analyze with Google's official Safe Browsing test malware URL flags
   the link inside url_checks.flagged_urls and returns risk_level=High.
3. Backend logs contain metadata only (never the raw URL or SAFE_BROWSING_API_KEY).
4. Zero files written to disk.
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fastapi.testclient import TestClient

from backend.main import app, logger as api_logger
from backend.trust.safe_browsing import extract_urls

TEST_MALWARE_URL = "http://testsafebrowsing.appspot.com/s/malware.html"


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
    checks: list[tuple[str, bool, str]] = []

    # 1. URL extractor unit check
    extracted = extract_urls(
        f"Click ({TEST_MALWARE_URL}), or repeat {TEST_MALWARE_URL}. Not a url: example/foo"
    )
    checks.append(
        (
            "URL extraction deduplicates & trims punctuation",
            extracted == [TEST_MALWARE_URL],
            f"got {extracted}",
        )
    )

    log_handler = _MemoryLogHandler()
    api_logger.addHandler(log_handler)
    client = TestClient(app)
    files_before = _snapshot_project_files()

    try:
        # 2. Full /api/analyze request with Google Safe Browsing test malware URL
        sample_msg = (
            "Urgent bank verification: please open this link to avoid account freeze: "
            f"{TEST_MALWARE_URL}"
        )
        res = client.post("/api/analyze", data={"language": "en", "text": sample_msg})
        checks.append(
            ("POST /api/analyze HTTP 200", res.status_code == 200, f"status={res.status_code}")
        )

        if res.status_code == 200:
            payload = res.json()
            url_checks = payload.get("url_checks", {})
            sb_status = url_checks.get("status")
            flagged = url_checks.get("flagged_urls", [])
            flagged_urls = [item.get("url") for item in flagged]
            risk_level = payload.get("risk_level")

            if sb_status == "disabled":
                checks.append(
                    (
                        "Safe Browsing API key configured",
                        False,
                        "status=disabled — set SAFE_BROWSING_API_KEY in .env",
                    )
                )
            else:
                checks.append(
                    (
                        "Safe Browsing checked test URL",
                        sb_status == "checked" and url_checks.get("checked_count", 0) >= 1,
                        f"status={sb_status}, checked={url_checks.get('checked_count')}",
                    )
                )
                checks.append(
                    (
                        "Known test malware URL flagged",
                        TEST_MALWARE_URL in flagged_urls,
                        f"flagged={flagged}",
                    )
                )
                checks.append(
                    (
                        "Verdict escalated to High risk",
                        risk_level == "High",
                        f"risk_level={risk_level}",
                    )
                )
                has_link_flag = any(
                    rf.get("signal") == "Suspicious Link"
                    for rf in payload.get("red_flags", [])
                )
                checks.append(
                    (
                        "Suspicious Link red flag present",
                        has_link_flag,
                        f"red_flags={len(payload.get('red_flags', []))}",
                    )
                )

        # 3. Persistence & log privacy checks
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
        sb_key = os.getenv("SAFE_BROWSING_API_KEY", "")
        leaked = [
            term
            for term in [TEST_MALWARE_URL, sb_key if len(sb_key) >= 8 else ""]
            if term and term in logs_joined
        ]
        checks.append(
            (
                "Logs contain metadata only (no URL / no key)",
                len(leaked) == 0,
                "clean" if not leaked else f"leaked: {leaked}",
            )
        )
    finally:
        api_logger.removeHandler(log_handler)

    print("Step 7 Safe Browsing Verification Checks:")
    all_passed = True
    for name, ok, detail in checks:
        if not ok:
            all_passed = False
        print(f"  [{'PASS' if ok else 'FAIL'}] {name} ({detail})")

    print("\nCaptured API log lines:")
    for line in log_handler.records:
        print(f"  {line}")

    print("\nOVERALL STEP 7 RESULT:", "PASS" if all_passed else "NEEDS REVIEW")
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())