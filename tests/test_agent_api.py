
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_agent_api_successful_lookup():
    response = client.post(
        "/agent-chat",
        json={
            "message": "Where is my order ORD1001?",
            "customer_id": "CUST001"
        }
    )

    assert response.status_code == 200
    assert response.json()["tool_used"] == "lookup_order"
    assert "Shipped" in response.json()["answer"]


def test_agent_api_unauthorized_access():
    response = client.post(
        "/agent-chat",
        json={
            "message": "Where is my order ORD1001?",
            "customer_id": "CUST002"
        }
    )

    assert response.status_code == 200
    assert "not authorized" in response.json()["answer"].lower()


def test_agent_api_missing_order_id():
    response = client.post(
        "/agent-chat",
        json={
            "message": "Where is my package?",
            "customer_id": "CUST001"
        }
    )

    assert response.status_code == 200
    assert "order ID" in response.json()["answer"]
