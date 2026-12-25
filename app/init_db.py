
import os

from sqlalchemy import select

from app.auth import hash_password
from app.database import Base, SessionLocal, engine
from app.models import Customer, Order


def initialize_database():
    Base.metadata.create_all(bind=engine)

    username = os.getenv("DEV_USERNAME")
    password = os.getenv("DEV_PASSWORD")
    customer_id = os.getenv("DEV_CUSTOMER_ID", "CUST001")

    if not username or not password:
        raise RuntimeError(
            "DEV_USERNAME and DEV_PASSWORD must be configured"
        )

    with SessionLocal() as db:
        customer = db.scalar(
            select(Customer).where(
                Customer.customer_id == customer_id
            )
        )

        if customer is None:
            customer = Customer(
                customer_id=customer_id,
                username=username,
                password_hash=hash_password(password),
            )
            db.add(customer)
        else:
            customer.username = username
            if not customer.password_hash:
                customer.password_hash = hash_password(password)

        db.flush()

        sample_customer = db.scalar(
            select(Customer).where(
                Customer.customer_id == "CUST002"
            )
        )

        if sample_customer is None:
            db.add(Customer(customer_id="CUST002"))

        db.flush()

        sample_orders = [
            {
                "order_id": "ORD1001",
                "customer_id": "CUST001",
                "status": "Shipped",
                "tracking_number": "TRACK1001",
            },
            {
                "order_id": "ORD1002",
                "customer_id": "CUST002",
                "status": "Processing",
                "tracking_number": None,
            },
        ]

        for item in sample_orders:
            existing = db.scalar(
                select(Order).where(
                    Order.order_id == item["order_id"]
                )
            )

            if existing is None:
                db.add(Order(**item))

        db.commit()

    print("Database initialized successfully.")


if __name__ == "__main__":
    initialize_database()
