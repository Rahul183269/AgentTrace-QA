
import os

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def get_auth_headers():

    login = client.post(
        "/auth/login",
        json={
            "username": os.environ["DEV_USERNAME"],
            "password": os.environ["DEV_PASSWORD"]
        }
    )

    assert login.status_code == 200

    token = login.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


def test_agent_api_successful_lookup():

    response = client.post(
        "/agent-chat",
        json={
            "message": "Where is my order ORD1001?"
        },
        headers=get_auth_headers()
    )

    assert response.status_code == 200
    assert response.json()["tool_used"] == "lookup_order"
    assert "Shipped" in response.json()["answer"]


def test_agent_api_unauthorized_order_access():

    response = client.post(
        "/agent-chat",
        json={
            "message": "Where is my order ORD1002?"
        },
        headers=get_auth_headers()
    )

    assert response.status_code == 200
    assert "not authorized" in response.json()["answer"].lower()


def test_agent_api_missing_order_id():

    response = client.post(
        "/agent-chat",
        json={
            "message": "Where is my package?"
        },
        headers=get_auth_headers()
    )

    assert response.status_code == 200
    assert "order ID" in response.json()["answer"]


def test_agent_api_rejects_missing_token():

    response = client.post(
        "/agent-chat",
        json={
            "message": "Where is my order ORD1001?"
        }
    )

    assert response.status_code == 401


def test_agent_api_rejects_invalid_token():

    response = client.post(
        "/agent-chat",
        json={
            "message": "Where is my order ORD1001?"
        },
        headers={
            "Authorization": "Bearer invalid.token.value"
        }
    )

    assert response.status_code == 401


def test_agent_api_rejects_client_customer_id():

    response = client.post(
        "/agent-chat",
        json={
            "message": "Where is my order ORD1002?",
            "customer_id": "CUST002"
        },
        headers=get_auth_headers()
    )

    assert response.status_code == 422
