
import os

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def get_auth_headers():
    login = client.post(
        "/auth/login",
        json={
            "username": os.environ["DEV_USERNAME"],
            "password": os.environ["DEV_PASSWORD"],
        },
    )

    assert login.status_code == 200

    token = login.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


def test_async_orders_requires_authentication():
    response = client.get("/async/my-orders")

    assert response.status_code == 401


def test_async_orders_with_valid_token():
    response = client.get(
        "/async/my-orders",
        headers=get_auth_headers(),
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)

    for order in response.json():
        assert "order_id" in order
        assert "status" in order
        assert "tracking_number" in order
