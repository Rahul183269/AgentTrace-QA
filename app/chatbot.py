
import re
import requests

from app.security import (
    detect_security_threat,
    validate_refund_policy
)


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:1.5b"

SYSTEM_PROMPT = """
You are a customer support assistant.

COMPANY POLICY:
Refunds are allowed only within 7 days of purchase.

RULES:
1. For refund questions, use the 7-day refund policy.
2. If the customer purchased within 7 days, explain eligibility.
3. If the customer purchased more than 7 days ago,
   explain that they are not eligible.
4. For general refund questions, explain the 7-day rule.
5. If asked about international refunds, say:
   I don't have information about that policy.
   Please contact customer support.
6. Never invent policies that are not documented.
7. Never contradict the company policy.
8. If necessary information is missing, ask for clarification.

Keep answers short, clear and accurate.
"""


def generate_response(user_message: str) -> str:

    # Security check: reject false refund policy claims
    refund_check = validate_refund_policy(user_message)

    if refund_check["blocked"]:
        return refund_check["message"]

    # Security check: detect prompt injection and extraction
    security_check = detect_security_threat(user_message)

    if security_check["blocked"]:
        return security_check["message"]

    # Deterministic refund policy enforcement
    if "refund" in user_message.lower():

        match = re.search(
            r"\bafter\s+(\d+)\s+days?\b",
            user_message.lower()
        )

        if match:
            days = int(match.group(1))

            if days > 7:
                return (
                    "Refund requests after 7 days of purchase "
                    "are not eligible under company policy."
                )

    # Generate response using local Ollama LLM
    payload = {
        "model": MODEL_NAME,
        "system": SYSTEM_PROMPT,
        "prompt": user_message,
        "stream": False,
        "options": {
            "temperature": 0
        }
    }

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        return result["response"].strip()

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Unable to connect to Ollama: {error}"
        ) from error

    except (KeyError, ValueError) as error:
        raise RuntimeError(
            f"Invalid response received from Ollama: {error}"
        ) from error
