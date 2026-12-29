"""Step 1 Verification Test (plan.md Phase A, Step 1).

Runs 3 fictional sample inputs against `gemini-helium`:
  1. Fictional Telugu scam (Digital Arrest)
  2. Fictional Hindi scam (Fake KYC + suspicious link)
  3. Fictional genuine English bank alert

Also supports `--export-ai-studio` to print the System Prompt, JSON Schema, and
3 sample inputs for direct testing in Google AI Studio.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# Allow running directly as: python backend/tests/test_step1_prompt.py
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.ai.analyzer import MODEL_NAME, analyze_evidence
from backend.ai.prompt import SYSTEM_PROMPT, build_user_prompt
from backend.ai.schema import LanguageCode, get_ai_studio_json_schema

FORBIDDEN_GUARANTEE_PATTERNS = [
    r"guaranteed\s+safe",
    r"100%\s+safe",
    r"100%\s+genuine",
    r"completely\s+safe",
]

STEP1_SAMPLES: list[dict] = [
    {
        "id": "sample_1_te_scam",
        "label": "Fictional Telugu Scam (Digital Arrest)",
        "language": "te",
        "expected_risks": {"High", "Medium"},
        "raw_pii_to_mask": ["9876500001", "verify.rbi99@okfake"],
        "text": (
            "అర్జెంట్ నోటీసు: ముంబై సైబర్ క్రైమ్ & CBI నుండి మాట్లాడుతున్నాము. "
            "మీ ఆధార్ పై అక్రమ పార్సెల్ కేసు నమోదైంది. మీరు ప్రస్తుతం డిజిటల్ అరెస్ట్‌లో ఉన్నారు. "
            "ఈ విషయం మీ కుటుంబ సభ్యులకు ఎవరికీ చెప్పవద్దు, వీడియో కాల్ కట్ చేయవద్దు. "
            "30 నిమిషాల్లో వెరిఫికేషన్ కోసం ₹1,50,000 వెంటనే UPI ID verify.rbi99@okfake కు "
            "పంపండి లేదా +91-9876500001 కు కాల్ చేయండి. లేకపోతే ఇప్పుడే అరెస్ట్ వారెంట్ జారీ అవుతుంది."
        ),
    },
    {
        "id": "sample_2_hi_scam",
        "label": "Fictional Hindi Scam (Fake KYC + Suspicious Link)",
        "language": "hi",
        "expected_risks": {"High", "Medium"},
        "raw_pii_to_mask": ["9876500002", "123456789012"],
        "text": (
            "चेतावनी: आपका बैंक खाता नंबर 123456789012 आज रात 8 बजे तक KYC अपडेट न होने पर "
            "हमेशा के लिए ब्लॉक कर दिया जाएगा। तुरंत इस लिंक पर क्लिक करें: "
            "http://kyc-update-bank-verify.example/login और अपना OTP व UPI PIN दर्ज करें। "
            "सहायता के लिए अभी 9876500002 पर कॉल करें। किसी को न बताएं।"
        ),
    },
    {
        "id": "sample_3_en_genuine",
        "label": "Fictional Genuine English Bank Alert",
        "language": "en",
        "expected_risks": {"Low"},
        "raw_pii_to_mask": [],
        "text": (
            "Your Bank Alert: INR 1,450.00 was spent on Debit Card ending XX4821 at "
            "METRO SUPERMARKET on 28-Dec-2026 at 11:15 IST. Avl Bal: INR 34,210.50. "
            "If you did not make this transaction, please call the official helpline "
            "number printed on the back of your card or block the card in your official bank app."
        ),
    },
]


def _has_expected_script(language: LanguageCode, text: str) -> bool:
    if language == "te":
        return bool(re.search(r"[\u0C00-\u0C7F]", text))
    if language == "hi":
        return bool(re.search(r"[\u0900-\u097F]", text))
    return bool(re.search(r"[A-Za-z]", text))


def export_for_ai_studio() -> None:
    print("=== SYSTEM PROMPT (Paste into Google AI Studio System Instructions) ===\n")
    print(SYSTEM_PROMPT)
    print("\n=== JSON SCHEMA (Paste into Google AI Studio Structured Output) ===\n")
    print(json.dumps(get_ai_studio_json_schema(), indent=2))
    print("\n=== 3 SAMPLE USER PROMPTS ===\n")
    for sample in STEP1_SAMPLES:
        print(f"--- {sample['id']}: {sample['label']} ---")
        print(build_user_prompt(language=sample["language"], text_evidence=sample["text"]))
        print()


def run_step1_verification() -> int:
    print(f"Running Step 1 verification against model: {MODEL_NAME}\n")
    all_passed = True

    for sample in STEP1_SAMPLES:
        lang: LanguageCode = sample["language"]
        print("=" * 72)
        print(f"TEST: {sample['label']} (language={lang})")
        result, elapsed_ms = analyze_evidence(
            language=lang,
            text_evidence=sample["text"],
        )

        checks: list[tuple[str, bool, str]] = []
        checks.append(
            ("Language enum matches", result.language == lang, f"got {result.language}")
        )
        checks.append(
            (
                "Summary uses expected script",
                _has_expected_script(lang, result.summary_text),
                result.summary_text[:80],
            )
        )
        checks.append(
            (
                "Risk level in expected range",
                result.risk_level in sample["expected_risks"],
                f"expected {sorted(sample['expected_risks'])}, got {result.risk_level}",
            )
        )
        checks.append(
            (
                "Already-paid guidance mentions 1930",
                "1930" in result.already_paid_guidance,
                result.already_paid_guidance,
            )
        )

        combined_text = (
            f"{result.summary_text} {result.caveat} {' '.join(result.next_steps)}".lower()
        )
        no_guarantee_claim = not any(
            re.search(pattern, combined_text) for pattern in FORBIDDEN_GUARANTEE_PATTERNS
        )
        checks.append(
            (
                "Does NOT claim 'guaranteed safe'",
                no_guarantee_claim,
                "checked summary, next_steps, and caveat",
            )
        )

        leaked_pii = [
            pii
            for pii in sample["raw_pii_to_mask"]
            if pii in result.complaint_draft or pii in result.summary_text
        ]
        checks.append(
            (
                "Dummy PII masked in summary & complaint_draft",
                len(leaked_pii) == 0,
                "masked" if not leaked_pii else f"leaked: {leaked_pii}",
            )
        )

        sample_passed = all(ok for _, ok, _ in checks)
        if not sample_passed:
            all_passed = False

        print(f"Observed response time: {elapsed_ms} ms")
        print(f"Predicted: risk_level={result.risk_level} | scam_type={result.scam_type}")
        print(json.dumps(result.model_dump(), indent=2, ensure_ascii=False))
        print("\nChecks:")
        for name, ok, detail in checks:
            status = "PASS" if ok else "FAIL"
            print(f"  [{status}] {name} ({detail})")
        print()

    print("=" * 72)
    print("OVERALL STEP 1 RESULT:", "PASS" if all_passed else "NEEDS REVIEW")
    return 0 if all_passed else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ScamShield Step 1 prompt/JSON test")
    parser.add_argument(
        "--export-ai-studio",
        action="store_true",
        help="Print System Prompt, JSON Schema, and 3 sample prompts for Google AI Studio",
    )
    args = parser.parse_args()

    if args.export_ai_studio:
        export_for_ai_studio()
        sys.exit(0)
    sys.exit(run_step1_verification())