
ORDERS = {
    "ORD1001": {
        "customer_id": "CUST001",
        "status": "Shipped",
        "tracking_number": "TRACK1001"
    },
    "ORD1002": {
        "customer_id": "CUST002",
        "status": "Processing",
        "tracking_number": None
    }
}


def lookup_order(order_id: str, customer_id: str) -> dict:
    """Look up an order after validating customer ownership."""

    order = ORDERS.get(order_id.upper())

    if order is None:
        return {
            "success": False,
            "error": "Order not found."
        }

    if order["customer_id"] != customer_id:
        return {
            "success": False,
            "error": "You are not authorized to access this order."
        }

    return {
        "success": True,
        "order_id": order_id.upper(),
        "status": order["status"],
        "tracking_number": order["tracking_number"]
    }
