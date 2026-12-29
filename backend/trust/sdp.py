"""Sensitive Data Protection (Google Cloud DLP) output masking for ScamShield (Step 8).

Masks personal data in displayed results and the generated complaint draft BEFORE
sending them to the browser:
  - Aadhaar numbers   -> [AADHAAR]
  - PAN numbers       -> [PAN]
  - Phone numbers     -> [PHONE]
  - UPI IDs           -> [UPI_ID]
  - Bank account nos. -> [ACCOUNT_NO]
  - Email addresses   -> [EMAIL]
  - Card numbers      -> [CARD_NO]

Preserves helpline `1930`, `cybercrime.gov.in`, amounts, dates, and already-masked
placeholders (`[PHONE]`, `[UPI_ID]`, `XX4821`, etc.).

Uses Google Cloud Sensitive Data Protection (google-cloud-dlp) when GCP_PROJECT_ID
and GCP credentials are configured, with a deterministic local regex safeguard/fallback
so raw PII is never leaked if Cloud SDP is not yet enabled locally.
"""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel

from backend.config import get_gcp_project_id

# Ordered local regexes (Email before UPI so user@example.com becomes [EMAIL], not [UPI_ID])
_RE_PAN = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b")
_RE_AADHAAR_SEP = re.compile(r"(?<!\d)[2-9]\d{3}[\s-]\d{4}[\s-]\d{4}(?!\d)")
_RE_AADHAAR_CTX = re.compile(
    r"(?i)(aadhaar|aadhar|आधार|ఆధార్)([^\d]{0,16})\b([2-9]\d{11})\b"
)
_RE_EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_RE_UPI = re.compile(r"\b[A-Za-z0-9._-]{2,64}@[A-Za-z][A-Za-z0-9]{1,31}\b")
_RE_PHONE_SPACED = re.compile(r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{4}[\s-]\d{5}(?!\d)")
_RE_PHONE_PLAIN = re.compile(r"(?<!\d)(?:\+91[\s-]?|0)?[6-9]\d{9}(?!\d)")
_RE_ACCOUNT_LONG = re.compile(r"(?<!\d)\d{11,18}(?!\d)")
_RE_ACCOUNT_CTX = re.compile(
    r"(?i)(account(?:\s*(?:no\.?|number))?|a/c(?:\s*no\.?)?|खाता(?:\s*(?:संख्या|नंबर))?|ఖాతా(?:\s*నంబర్)?)([^\d]{0,12})\b(\d{9,10})\b"
)

_LOCAL_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (_RE_PAN, "[PAN]"),
    (_RE_AADHAAR_SEP, "[AADHAAR]"),
    (_RE_EMAIL, "[EMAIL]"),
    (_RE_UPI, "[UPI_ID]"),
    (_RE_PHONE_SPACED, "[PHONE]"),
    (_RE_PHONE_PLAIN, "[PHONE]"),
    (_RE_ACCOUNT_LONG, "[ACCOUNT_NO]"),
)


class PiiMaskingSummary(BaseModel):
    provider: Literal["cloud_sdp", "local_fallback"] = "local_fallback"
    masked_items_count: int = 0


def _mask_local_single(text: str) -> tuple[str, int]:
    """Deterministic Indian PII masker that preserves 1930 and existing placeholders."""
    if not text:
        return text, 0

    total = 0
    current = text

    current, n = _RE_AADHAAR_CTX.subn(r"\1\2[AADHAAR]", current)
    total += n

    for pattern, placeholder in _LOCAL_RULES:
        current, n = pattern.subn(placeholder, current)
        total += n

    current, n = _RE_ACCOUNT_CTX.subn(r"\1\2[ACCOUNT_NO]", current)
    total += n

    return current, total


def _mask_with_cloud_sdp(texts: list[str], project_id: str) -> tuple[list[str], int]:
    """Batch-mask strings in a single Google Cloud DLP deidentify_content call."""
    from google.cloud import dlp_v2

    client = dlp_v2.DlpServiceClient()
    parent = f"projects/{project_id}/locations/global"

    inspect_config = {
        "min_likelihood": dlp_v2.Likelihood.LIKELY,
        "info_types": [
            {"name": "INDIA_AADHAAR_INDIVIDUAL"},
            {"name": "INDIA_PAN_INDIVIDUAL"},
            {"name": "PHONE_NUMBER"},
            {"name": "EMAIL_ADDRESS"},
            {"name": "CREDIT_CARD_NUMBER"},
        ],
        "custom_info_types": [
            {
                "info_type": {"name": "INDIA_UPI_ID"},
                "regex": {
                    "pattern": r"\b[A-Za-z0-9._-]{2,64}@[A-Za-z][A-Za-z0-9]{1,31}\b"
                },
                "likelihood": dlp_v2.Likelihood.VERY_LIKELY,
            },
            {
                "info_type": {"name": "INDIA_BANK_ACCOUNT"},
                "regex": {"pattern": r"\b\d{11,18}\b"},
                "likelihood": dlp_v2.Likelihood.LIKELY,
            },
        ],
        "rule_set": [
            {
                "info_types": [{"name": "PHONE_NUMBER"}],
                "rules": [
                    {
                        "exclusion_rule": {
                            "dictionary": {"word_list": {"words": ["1930"]}},
                            "matching_type": dlp_v2.MatchingType.MATCHING_TYPE_FULL_MATCH,
                        }
                    }
                ],
            }
        ],
    }

    deidentify_config = {
        "info_type_transformations": {
            "transformations": [
                {
                    "info_types": [{"name": "INDIA_AADHAAR_INDIVIDUAL"}],
                    "primitive_transformation": {
                        "replace_config": {"new_value": {"string_value": "[AADHAAR]"}}
                    },
                },
                {
                    "info_types": [{"name": "INDIA_PAN_INDIVIDUAL"}],
                    "primitive_transformation": {
                        "replace_config": {"new_value": {"string_value": "[PAN]"}}
                    },
                },
                {
                    "info_types": [{"name": "EMAIL_ADDRESS"}],
                    "primitive_transformation": {
                        "replace_config": {"new_value": {"string_value": "[EMAIL]"}}
                    },
                },
                {
                    "info_types": [{"name": "INDIA_UPI_ID"}],
                    "primitive_transformation": {
                        "replace_config": {"new_value": {"string_value": "[UPI_ID]"}}
                    },
                },
                {
                    "info_types": [{"name": "PHONE_NUMBER"}],
                    "primitive_transformation": {
                        "replace_config": {"new_value": {"string_value": "[PHONE]"}}
                    },
                },
                {
                    "info_types": [{"name": "INDIA_BANK_ACCOUNT"}],
                    "primitive_transformation": {
                        "replace_config": {"new_value": {"string_value": "[ACCOUNT_NO]"}}
                    },
                },
                {
                    "info_types": [{"name": "CREDIT_CARD_NUMBER"}],
                    "primitive_transformation": {
                        "replace_config": {"new_value": {"string_value": "[CARD_NO]"}}
                    },
                },
            ]
        }
    }

    table_item = {
        "table": {
            "headers": [{"name": "text"}],
            "rows": [{"values": [{"string_value": s}]} for s in texts],
        }
    }

    response = client.deidentify_content(
        request={
            "parent": parent,
            "inspect_config": inspect_config,
            "deidentify_config": deidentify_config,
            "item": table_item,
        }
    )

    masked_texts = [
        row.values[0].string_value for row in response.item.table.rows
    ]

    cloud_count = 0
    if response.overview and response.overview.transformation_summaries:
        for summary in response.overview.transformation_summaries:
            for res in summary.results:
                cloud_count += int(res.count)

    # Light safety sweep with local rules for any residual Indian UPI / contextual Aadhaar patterns
    final_texts: list[str] = []
    extra_count = 0
    for item in masked_texts:
        cleaned, added = _mask_local_single(item)
        final_texts.append(cleaned)
        extra_count += added

    return final_texts, cloud_count + extra_count


def mask_sensitive_texts(texts: list[str]) -> tuple[list[str], PiiMaskingSummary]:
    """Mask a batch of output strings via Cloud SDP (or local fallback if unconfigured)."""
    if not texts:
        return [], PiiMaskingSummary(provider="local_fallback", masked_items_count=0)

    project_id = get_gcp_project_id()
    if project_id:
        try:
            masked, count = _mask_with_cloud_sdp(texts, project_id)
            return masked, PiiMaskingSummary(
                provider="cloud_sdp",
                masked_items_count=count,
            )
        except Exception:
            # Graceful fallback so outputs are still masked if Cloud DLP API/creds fail
            pass

    masked_local: list[str] = []
    total_local = 0
    for item in texts:
        cleaned, n = _mask_local_single(item)
        masked_local.append(cleaned)
        total_local += n

    return masked_local, PiiMaskingSummary(
        provider="local_fallback",
        masked_items_count=total_local,
    )