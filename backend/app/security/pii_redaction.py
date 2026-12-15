
import re


PII_PATTERNS = [
    # Email addresses
    (
        re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
        "[REDACTED_EMAIL]",
    ),

    # Indian PAN
    (
        re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b", re.IGNORECASE),
        "[REDACTED_PAN]",
    ),

    # Aadhaar: 12 digits, optionally separated by spaces or hyphens
    (
        re.compile(r"(?<!\d)\d{4}[\s-]?\d{4}[\s-]?\d{4}(?!\d)"),
        "[REDACTED_AADHAAR]",
    ),

    # 16-digit payment card number
    (
        re.compile(r"(?<!\d)(?:\d[ -]?){15}\d(?!\d)"),
        "[REDACTED_CARD]",
    ),

    # Indian mobile numbers with optional +91 prefix
    (
        re.compile(r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)"),
        "[REDACTED_PHONE]",
    ),

    # IFSC code
    (
        re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b", re.IGNORECASE),
        "[REDACTED_IFSC]",
    ),
]


def redact_pii(text: str) -> str:
    """Mask common Indian banking PII before sending text to an LLM."""

    if not isinstance(text, str):
        return text

    for pattern, replacement in PII_PATTERNS:
        text = pattern.sub(replacement, text)

    return text
