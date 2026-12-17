
from app.agent import run_agent
from app.tools import lookup_order


def test_successful_order_lookup():
    result = run_agent(
        "Where is my order ORD1001?",
        "CUST001"
    )

    assert result["tool_used"] == "lookup_order"
    assert "Shipped" in result["answer"]
    assert "TRACK1001" in result["answer"]


def test_order_not_found():
    result = lookup_order("ORD9999", "CUST001")

    assert result["success"] is False
    assert result["error"] == "Order not found."


def test_unauthorized_order_access():
    result = lookup_order("ORD1001", "CUST002")

    assert result["success"] is False
    assert "not authorized" in result["error"]


def test_missing_order_id():
    result = run_agent(
        "Where is my package?",
        "CUST001"
    )

    assert result["tool_used"] is None
    assert "order ID" in result["answer"]


def test_processing_order_lookup():
    result = run_agent(
        "Check order ORD1002",
        "CUST002"
    )

    assert result["tool_used"] == "lookup_order"
    assert "Processing" in result["answer"]
    assert "tracking number" not in result["answer"].lower()
