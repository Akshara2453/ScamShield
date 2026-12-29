"""Strict structured JSON schema for ScamShield analysis (plan.md Section 4)."""

from typing import Literal
from pydantic import BaseModel, Field

LanguageCode = Literal["en", "hi", "te"]
RiskLevel = Literal["High", "Medium", "Low"]
ScamType = Literal[
    "Digital Arrest",
    "Fake KYC",
    "UPI Payment Trap",
    "Investment Offer",
    "Other",
    "None Detected",
]
RedFlagSignal = Literal[
    "Urgency",
    "Impersonation",
    "Secrecy",
    "Payment Demand",
    "Suspicious Link",
]


class RedFlag(BaseModel):
    signal: RedFlagSignal = Field(
        description=(
            "Category of red flag detected: Urgency, Impersonation, Secrecy, "
            "Payment Demand, or Suspicious Link."
        )
    )
    evidence: str = Field(
        description=(
            "Short exact quote or visual/audio description from the submitted evidence. "
            "Mask any personal data such as phone numbers, UPI IDs, account numbers, "
            "Aadhaar, or PAN with placeholders like [PHONE], [UPI_ID], [ACCOUNT_NO]."
        )
    )
    why_it_matters: str = Field(
        description=(
            "One-sentence plain-language explanation in the requested output language "
            "explaining why this signal is a risk indicator."
        )
    )


class ScamAnalysisResult(BaseModel):
    language: LanguageCode = Field(
        description="Output language code: 'en' (English), 'hi' (Hindi), or 'te' (Telugu)."
    )
    risk_level: RiskLevel = Field(
        description="Overall risk indicator level: 'High', 'Medium', or 'Low'."
    )
    scam_type: ScamType = Field(
        description=(
            "Detected scam category: 'Digital Arrest', 'Fake KYC', 'UPI Payment Trap', "
            "'Investment Offer', 'Other', or 'None Detected'."
        )
    )
    red_flags: list[RedFlag] = Field(
        description=(
            "List of detected red flags with signal, masked evidence, and one-sentence "
            "explanation. Empty list if no red flags are found."
        )
    )
    summary_text: str = Field(
        description=(
            "Short, calm, plain-language explanation (2-4 sentences) in the requested "
            "language suitable for reading aloud. Frame as risk indicators detected or "
            "no clear scam indicators detected; NEVER say guaranteed safe."
        )
    )
    next_steps: list[str] = Field(
        description=(
            "List of 3 to 4 concrete actions in the requested language. For Medium or "
            "High risk, the first item MUST tell the user to stop and not pay or share "
            "OTP/PIN, and the list must include an official verification step."
        )
    )
    already_paid_guidance: str = Field(
        description=(
            "Short reminder in the requested language instructing the user to call "
            "helpline 1930 immediately and report on cybercrime.gov.in if money was sent."
        )
    )
    complaint_draft: str = Field(
        description=(
            "Structured, ready-to-copy draft complaint in the requested language "
            "formatted for cybercrime.gov.in / 1930 with incident type, brief summary, "
            "timeline placeholder ([DATE_TIME]), amount/UTR placeholders, and masked "
            "personal data placeholders ([PHONE], [UPI_ID], [ACCOUNT_NO], [AADHAAR], [PAN])."
        )
    )
    caveat: str = Field(
        description=(
            "Short reminder in the requested language that this is an AI risk-indicator "
            "check, not a guarantee of safety and not legal or banking advice."
        )
    )


def get_ai_studio_json_schema() -> dict:
    """Return standard JSON Schema dict for pasting into Google AI Studio."""
    return ScamAnalysisResult.model_json_schema()