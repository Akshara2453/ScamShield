"""Step 8 Verification Test (plan.md Phase C, Step 8 — Sensitive Data Protection).

Verifies:
1. Direct SDP masking replaces Aadhaar, PAN, phone number, UPI ID, bank account,
   and email with placeholders while preserving helpline `1930`, `cybercrime.gov.in`,
   and already-masked `XX4821`.
2. End-to-end POST /api/analyze with a fictional message containing dummy phone + UPI ID
   masks raw PII in summary_text, complaint_draft, and red_flags.
3. Optional `--require-cloud-sdp` flag verifies Google Cloud DLP specifically ran
   (provider == "cloud_sdp") rather than local fallback.
4. Zero raw PII in logs and zero files written to disk.

Usage:
  python backend/tests/test_step8_sdp.py
  python backend/tests/test_step8_sdp.py --require-cloud-sdp
"""

from __future__ import annotations

import argparse
import json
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
from backend.trust.sdp import mask_sensitive_texts

DUMMY_AADHAAR = "2345 6789 0123"
DUMMY_PAN = "ABCDE1234F"
DUMMY_PHONE = "+91-9876543210"
DUMMY_PHONE_PLAIN = "9876543210"
DUMMY_UPI = "ramesh.verify@okfake"
DUMMY_ACCOUNT = "12345678901234"
DUMMY_EMAIL = "victim.demo@example.com"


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
    parser = argparse.ArgumentParser(description="ScamShield Step 8 SDP test")
    parser.add_argument(
        "--require-cloud-sdp",
        action="store_true",
        help="Fail if provider is local_fallback instead of live Google Cloud SDP.",
    )
    args = parser.parse_args()

    checks: list[tuple[str, bool, str]] = []

    # 1. Direct SDP masking check on raw unmasked text (proves SDP itself masks PII)
    raw_draft = (
        f"Summary: Scammer called from {DUMMY_PHONE} asking transfer from account "
        f"{DUMMY_ACCOUNT} to UPI {DUMMY_UPI}. Shared Aadhaar {DUMMY_AADHAAR}, "
        f"PAN {DUMMY_PAN}, email {DUMMY_EMAIL}. Card XX4821 alert. "
        "Call 1930 and report at cybercrime.gov.in."
    )
    masked_list, direct_summary = mask_sensitive_texts([raw_draft])
    masked_draft = masked_list[0]

    print("Direct SDP Masking Output:")
    print(f"  Provider: {direct_summary.provider} (masked_items_count={direct_summary.masked_items_count})")
    print(f"  Masked:   {masked_draft}\n")

    raw_items = [
        DUMMY_AADHAAR,
        DUMMY_PAN,
        DUMMY_PHONE_PLAIN,
        DUMMY_UPI,
        DUMMY_ACCOUNT,
        DUMMY_EMAIL,
    ]
    still_exposed = [item for item in raw_items if item in masked_draft]
    checks.append(
        (
            "Direct SDP masked all dummy PII types",
            len(still_exposed) == 0,
            "all masked" if not still_exposed else f"exposed: {still_exposed}",
        )
    )
    checks.append(
        (
            "Direct SDP preserved 1930, cybercrime.gov.in, and XX4821",
            "1930" in masked_draft
            and "cybercrime.gov.in" in masked_draft
            and "XX4821" in masked_draft,
            "checked preserved tokens",
        )
    )
    if args.require_cloud_sdp:
        checks.append(
            (
                "Live Google Cloud SDP active (--require-cloud-sdp)",
                direct_summary.provider == "cloud_sdp",
                f"provider={direct_summary.provider}",
            )
        )

    # 2. End-to-end /api/analyze check with dummy phone & UPI ID
    log_handler = _MemoryLogHandler()
    api_logger.addHandler(log_handler)
    client = TestClient(app)
    files_before = _snapshot_project_files()

    try:
        sample_msg = (
            f"URGENT KYC BLOCK: Transfer Rs 5,000 immediately to UPI {DUMMY_UPI} "
            f"or call {DUMMY_PHONE} within 15 minutes to keep account {DUMMY_ACCOUNT} open."
        )
        res = client.post("/api/analyze", data={"language": "en", "text": sample_msg})
        checks.append(
            ("POST /api/analyze HTTP 200", res.status_code == 200, f"status={res.status_code}")
        )

        if res.status_code == 200:
            payload = res.json()
            serialized = json.dumps(payload, ensure_ascii=False)
            leaked_in_response = [
                item
                for item in (DUMMY_PHONE_PLAIN, DUMMY_UPI, DUMMY_ACCOUNT)
                if item in serialized
            ]
            checks.append(
                (
                    "No raw dummy phone/UPI/account in API JSON response",
                    len(leaked_in_response) == 0,
                    "masked" if not leaked_in_response else f"leaked: {leaked_in_response}",
                )
            )
            checks.append(
                (
                    "Placeholder tokens present in complaint_draft",
                    "[PHONE]" in payload.get("complaint_draft", "")
                    or "[UPI_ID]" in payload.get("complaint_draft", "")
                    or "[ACCOUNT_NO]" in payload.get("complaint_draft", ""),
                    "checked complaint_draft placeholders",
                )
            )
            pii_meta = payload.get("pii_masking", {})
            checks.append(
                (
                    "Response includes pii_masking status",
                    pii_meta.get("provider") in {"cloud_sdp", "local_fallback"},
                    json.dumps(pii_meta),
                )
            )
            if args.require_cloud_sdp:
                checks.append(
                    (
                        "End-to-end used live Cloud SDP",
                        pii_meta.get("provider") == "cloud_sdp",
                        f"provider={pii_meta.get('provider')}",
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
        leaked_logs = [
            item
            for item in (DUMMY_PHONE_PLAIN, DUMMY_UPI, DUMMY_ACCOUNT)
            if item in logs_joined
        ]
        checks.append(
            (
                "Backend logs contain metadata only (no PII)",
                len(leaked_logs) == 0,
                "clean" if not leaked_logs else f"leaked: {leaked_logs}",
            )
        )
    finally:
        api_logger.removeHandler(log_handler)

    print("Step 8 SDP Verification Checks:")
    all_passed = True
    for name, ok, detail in checks:
        if not ok:
            all_passed = False
        print(f"  [{'PASS' if ok else 'FAIL'}] {name} ({detail})")

    print("\nCaptured API log lines:")
    for line in log_handler.records:
        print(f"  {line}")

    print("\nOVERALL STEP 8 RESULT:", "PASS" if all_passed else "NEEDS REVIEW")
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())