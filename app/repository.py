
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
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


def get_customer_orders(
    db: Session,
    customer_id: str,
) -> list[Order]:
    """Retrieve all orders belonging to one customer."""

    statement = (
        select(Order)
        .join(Customer, Order.customer_id == Customer.customer_id)
        .where(Customer.customer_id == customer_id)
        .order_by(Order.order_id)
    )

    return list(db.scalars(statement).all())


def get_orders(
    db: Session,
    customer_id: str | None = None,
    status: str | None = None,
    offset: int = 0,
    limit: int = 10,
    sort_by: str = "order_id",
    descending: bool = False,
) -> list[Order]:
    """Filter, sort and paginate orders."""

    if offset < 0:
        raise ValueError("Offset cannot be negative")

    if limit < 1 or limit > 100:
        raise ValueError("Limit must be between 1 and 100")

    allowed_sort_fields = {
        "order_id": Order.order_id,
        "status": Order.status,
    }

    if sort_by not in allowed_sort_fields:
        raise ValueError("Unsupported sort field")

    statement = select(Order)

    if customer_id:
        statement = statement.where(
            Order.customer_id == customer_id
        )

    if status:
        statement = statement.where(
            Order.status.ilike(status)
        )

    sort_column = allowed_sort_fields[sort_by]

    if descending:
        sort_column = sort_column.desc()
    else:
        sort_column = sort_column.asc()

    statement = (
        statement
        .order_by(sort_column)
        .offset(offset)
        .limit(limit)
    )

    return list(db.scalars(statement).all())


def count_orders(
    db: Session,
    customer_id: str | None = None,
    status: str | None = None,
) -> int:
    """Count orders matching optional filters."""

    statement = select(func.count(Order.id))

    if customer_id:
        statement = statement.where(
            Order.customer_id == customer_id
        )

    if status:
        statement = statement.where(
            Order.status.ilike(status)
        )

    return db.scalar(statement) or 0


def get_orders_with_customers(
    db: Session,
) -> list[tuple[Order, Customer]]:
    """Retrieve orders together with their customer records."""

    statement = (
        select(Order, Customer)
        .join(Customer, Order.customer_id == Customer.customer_id)
        .order_by(Order.order_id)
    )

    return list(db.execute(statement).all())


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

    try:
        db.add(customer)
        db.commit()
        db.refresh(customer)
        return customer

    except IntegrityError:
        db.rollback()
        raise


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

    try:
        db.add(order)
        db.commit()
        db.refresh(order)
        return order

    except IntegrityError:
        db.rollback()
        raise


def update_order_status(
    db: Session,
    order_id: str,
    new_status: str,
) -> Order | None:
    """Update an order status inside a transaction."""

    order = get_order_by_id(db, order_id)

    if order is None:
        return None

    try:
        order.status = new_status
        db.commit()
        db.refresh(order)
        return order

    except Exception:
        db.rollback()
        raise



def create_orders_bulk(
    db: Session,
    orders_data: list[dict],
) -> list[Order]:
    """Create multiple orders as one atomic transaction."""

    try:
        orders = [
            Order(
                order_id=item["order_id"].upper(),
                customer_id=item["customer_id"],
                status=item["status"],
                tracking_number=item.get("tracking_number"),
            )
            for item in orders_data
        ]

        db.add_all(orders)
        db.commit()

        for order in orders:
            db.refresh(order)

        return orders

    except Exception:
        db.rollback()
        raise
