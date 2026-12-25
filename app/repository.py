
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Customer, Order


def get_customer_by_username(
    db: Session,
    username: str,
) -> Customer | None:
    statement = select(Customer).where(
        Customer.username == username
    )
    return db.scalar(statement)


def get_customer_by_id(
    db: Session,
    customer_id: str,
) -> Customer | None:
    statement = select(Customer).where(
        Customer.customer_id == customer_id
    )
    return db.scalar(statement)


def get_order_by_id(
    db: Session,
    order_id: str,
) -> Order | None:
    statement = select(Order).where(
        Order.order_id == order_id.upper()
    )
    return db.scalar(statement)


def create_customer(
    db: Session,
    customer_id: str,
    username: str | None = None,
    password_hash: str | None = None,
) -> Customer:
    customer = Customer(
        customer_id=customer_id,
        username=username,
        password_hash=password_hash,
    )

    db.add(customer)
    db.commit()
    db.refresh(customer)

    return customer


def create_order(
    db: Session,
    order_id: str,
    customer_id: str,
    status: str,
    tracking_number: str | None = None,
) -> Order:
    order = Order(
        order_id=order_id.upper(),
        customer_id=customer_id,
        status=status,
        tracking_number=tracking_number,
    )

    db.add(order)
    db.commit()
    db.refresh(order)

    return order
