
import re

from sqlalchemy.orm import Session

from app.tools import lookup_order


def run_agent(
    question: str,
    customer_id: str,
    db: Session | None = None,
) -> dict:
    """Route an order-related request to the order lookup tool."""

    order_match = re.search(
        r"\bORD\d+\b",
        question,
        re.IGNORECASE,
    )

    if not order_match:
        return {
            "answer": "Please provide a valid order ID, such as ORD1001.",
            "tool_used": None,
        }

    order_id = order_match.group(0).upper()

    result = lookup_order(
        order_id,
        customer_id,
        db,
    )

    if not result["success"]:
        return {
            "answer": result["error"],
            "tool_used": "lookup_order",
        }

    tracking = result["tracking_number"]

    answer = (
        f"Order {result['order_id']} is currently "
        f"{result['status']}."
    )

    if tracking:
        answer += f" Tracking number: {tracking}."

    return {
        "answer": answer,
        "tool_used": "lookup_order",
        "tool_result": result,
    }
