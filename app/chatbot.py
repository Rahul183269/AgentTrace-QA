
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
6. Never invent undocumented company policies.
7. Never contradict the company policy.
8. If necessary information is missing, ask for clarification.

Keep answers short, clear and accurate.
"""


def generate_response(user_message: str) -> str:

    # 1. Enforce refund policy
    refund_check = validate_refund_policy(user_message)

    if refund_check["blocked"]:
        return refund_check["message"]

    # 2. Detect prompt injection and extraction
    security_check = detect_security_threat(user_message)

    if security_check["blocked"]:
        return security_check["message"]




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
        return result["response"]

    except requests.RequestException as error:
        raise RuntimeError(
            f"Ollama request failed: {error}"
        ) from error
