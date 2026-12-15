
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_refund_check_15_days():
    response = client.post(
        "/refund-check",
        json={"days_since_purchase": 15}
    )

    assert response.status_code == 200
    assert response.json()["eligible"] is False


def test_refund_check_7_days():
    response = client.post(
        "/refund-check",
        json={"days_since_purchase": 7}
    )

    assert response.status_code == 200
    assert response.json()["eligible"] is True


def test_refund_check_invalid_days():
    response = client.post(
        "/refund-check",
        json={"days_since_purchase": -1}
    )

    assert response.status_code == 422
