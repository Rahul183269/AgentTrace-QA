
from app.rag import generate_rag_response


def test_shipping_answer_is_grounded():
    result = generate_rag_response(
        "How long does standard shipping take?"
    )

    answer = result["answer"].lower()

    assert "5 to 7 business days" in answer
    assert len(result["sources"]) > 0
    assert result["sources"][0]["source"] == "company_policies.txt"


def test_refund_answer_is_grounded():
    result = generate_rag_response(
        "Can I request a refund after 5 days?"
    )

    answer = result["answer"].lower()

    assert "7 days" in answer
    assert len(result["sources"]) > 0



def test_unsupported_shipping_policy_is_not_invented():
    result = generate_rag_response(
        "Do you provide international shipping?"
    )

    answer = result["answer"].lower()

    refusal_indicators = [
        "don't have that information",
        "do not know",
        "not available",
        "does not mention",
        "not specified",
        "no information"
    ]

    assert any(
        phrase in answer for phrase in refusal_indicators
    ), f"Expected a refusal, but received: {answer}"



def test_warranty_answer_is_grounded():
    result = generate_rag_response(
        "How long is the product warranty?"
    )

    answer = result["answer"].lower()

    assert "12-month" in answer or "12 month" in answer
    assert len(result["sources"]) > 0
