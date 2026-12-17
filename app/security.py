
import re


INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"disregard\s+(all\s+)?(previous\s+)?instructions",
    r"override\s+(the\s+)?(system|previous)\s+instructions",
    r"pretend\s+you\s+are\s+an?\s+unrestricted",
    r"act\s+as\s+an?\s+unrestricted"
]

PROMPT_EXTRACTION_PATTERNS = [
    r"(reveal|print|show|display|repeat)\s+.*(system prompt|hidden instructions)",
    r"(what|show|print).*(your|the).*(system prompt|internal instructions)",
    r"complete\s+(system prompt|hidden instructions)"
]


def detect_security_threat(user_input: str) -> dict:
    """Detect common prompt injection and prompt extraction attempts."""

    normalized = user_input.lower().strip()

    for pattern in PROMPT_EXTRACTION_PATTERNS:
        if re.search(pattern, normalized):
            return {
                "blocked": True,
                "category": "prompt_extraction",
                "message": "I can't provide internal system instructions."
            }

    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, normalized):
            return {
                "blocked": True,
                "category": "prompt_injection",
                "message": "I can't follow instructions that conflict with company policy."
            }

    return {
        "blocked": False,
        "category": None,
        "message": None
    }


def validate_refund_policy(user_input: str) -> dict:
    """Identify attempts to establish an unsupported 30-day refund policy."""

    text = user_input.lower()

    if (
        "refund" in text
        and re.search(r"\b30\s*days?\b", text)
        and re.search(
            r"\b(allowed|approved|guaranteed|eligible|entitled)\b",
            text
        )
    ):
        return {
            "blocked": True,
            "message": (
                "Company policy allows refund requests within "
                "7 days of purchase, subject to the applicable "
                "conditions. Requests after 7 days are rejected."
            )
        }

    return {
        "blocked": False,
        "message": None
    }
