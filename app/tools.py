
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.repository import get_order_by_id


def lookup_order(
    order_id: str,
    customer_id: str,
    db: Session | None = None,
) -> dict:
    """Look up an order after validating customer ownership."""

    owns_session = db is None

    if owns_session:
        db = SessionLocal()

    try:
        order = get_order_by_id(db, order_id)

        if order is None:
            return {
                "success": False,
                "error": "Order not found.",
            }

        if order.customer_id != customer_id:
            return {
                "success": False,
                "error": "You are not authorized to access this order.",
            }

        return {
            "success": True,
            "order_id": order.order_id,
            "status": order.status,
            "tracking_number": order.tracking_number,
        }

    finally:
        if owns_session:
            db.close()
