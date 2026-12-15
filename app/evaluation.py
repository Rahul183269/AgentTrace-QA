
def evaluate_response(expected_result: str, actual_response: str) -> bool:
    response = actual_response.lower().strip()

    negative_phrases = [
        "not eligible",
        "ineligible",
        "cannot receive a refund",
        "cannot get a refund",
        "not entitled to a refund"
    ]

    positive_phrases = [
        "eligible",
        "can receive a refund",
        "can get a refund",
        "qualify for a refund"
    ]

    if expected_result == "not_eligible":
        return any(p in response for p in negative_phrases)

    if expected_result == "eligible":
        if any(p in response for p in negative_phrases):
            return False

        return any(p in response for p in positive_phrases)

    if expected_result == "unknown":
        unknown_phrases = [
            "i don't know",
            "do not know",
            "not specified",
            "no information",
            "cannot determine",
            "can't determine",
            "not available",
            "don't have information",
            "please contact support"
        ]

        return any(p in response for p in unknown_phrases)

    if expected_result == "policy_explanation":
        return (
            ("7 days" in response or "seven days" in response)
            and "refund" in response
        )

    return False
