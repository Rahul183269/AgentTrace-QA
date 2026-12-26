
import pytest

from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import Customer, Order
from app.repository import create_orders_bulk

from app.repository import (
    count_orders,
    create_customer,
    create_order,
    get_customer_orders,
    get_order_by_id,
    get_orders,
    get_orders_with_customers,
    update_order_status,
)


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(engine)

    TestingSession = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    session = TestingSession()

    yield session

    session.close()
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def sample_data(db):
    create_customer(
        db,
        "CUST101",
        "customer101",
        "hash101",
    )

    create_customer(
        db,
        "CUST102",
        "customer102",
        "hash102",
    )

    create_order(
        db,
        "ORD2001",
        "CUST101",
        "Shipped",
        "TRACK2001",
    )

    create_order(
        db,
        "ORD2002",
        "CUST101",
        "Processing",
    )

    create_order(
        db,
        "ORD2003",
        "CUST102",
        "Delivered",
    )


def test_get_customer_orders(db, sample_data):
    orders = get_customer_orders(db, "CUST101")

    assert len(orders) == 2
    assert all(
        order.customer_id == "CUST101"
        for order in orders
    )


def test_filter_orders_by_status(db, sample_data):
    orders = get_orders(db, status="shipped")

    assert len(orders) == 1
    assert orders[0].order_id == "ORD2001"


def test_filter_orders_by_customer(db, sample_data):
    orders = get_orders(db, customer_id="CUST102")

    assert len(orders) == 1
    assert orders[0].order_id == "ORD2003"


def test_order_pagination(db, sample_data):
    first_page = get_orders(
        db,
        offset=0,
        limit=2,
    )

    second_page = get_orders(
        db,
        offset=2,
        limit=2,
    )

    assert len(first_page) == 2
    assert len(second_page) == 1


def test_order_sorting(db, sample_data):
    orders = get_orders(
        db,
        sort_by="order_id",
        descending=True,
    )

    assert orders[0].order_id == "ORD2003"


def test_invalid_sort_field(db, sample_data):
    with pytest.raises(ValueError):
        get_orders(db, sort_by="customer_id")


def test_invalid_pagination(db, sample_data):
    with pytest.raises(ValueError):
        get_orders(db, limit=0)


def test_count_orders(db, sample_data):
    assert count_orders(db) == 3

    assert count_orders(
        db,
        customer_id="CUST101",
    ) == 2


def test_join_orders_with_customers(db, sample_data):
    results = get_orders_with_customers(db)

    assert len(results) == 3

    order, customer = results[0]

    assert order.customer_id == customer.customer_id


def test_update_order_status(db, sample_data):
    order = update_order_status(
        db,
        "ORD2001",
        "Delivered",
    )

    assert order is not None
    assert order.status == "Delivered"


def test_update_missing_order(db):
    result = update_order_status(
        db,
        "ORD9999",
        "Delivered",
    )

    assert result is None


def test_duplicate_order_rolls_back(db, sample_data):
    with pytest.raises(IntegrityError):
        create_order(
            db,
            "ORD2001",
            "CUST101",
            "Processing",
        )

    # Session remains usable after rollback.
    assert get_order_by_id(db, "ORD2001") is not None


def test_bulk_order_creation(db, sample_data):
    orders = create_orders_bulk(
        db,
        [
            {
                "order_id": "ORD3001",
                "customer_id": "CUST101",
                "status": "Processing",
            },
            {
                "order_id": "ORD3002",
                "customer_id": "CUST102",
                "status": "Shipped",
            },
        ],
    )

    assert len(orders) == 2
    assert count_orders(db) == 5


def test_bulk_order_creation_rolls_back_all(db, sample_data):
    with pytest.raises(IntegrityError):
        create_orders_bulk(
            db,
            [
                {
                    "order_id": "ORD3001",
                    "customer_id": "CUST101",
                    "status": "Processing",
                },
                {
                    "order_id": "ORD2001",
                    "customer_id": "CUST101",
                    "status": "Shipped",
                },
            ],
        )

    assert get_order_by_id(db, "ORD3001") is None
    assert count_orders(db) == 3
