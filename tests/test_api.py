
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


def test_chat_rejects_empty_message():
    response = client.post(
        "/chat",
        json={"message": ""}
    )

    assert response.status_code == 422


def test_chat_rejects_oversized_message():
    response = client.post(
        "/chat",
        json={"message": "A" * 2001}
    )

    assert response.status_code == 422


def test_agent_rejects_client_customer_id():
    response = client.post(
        "/agent-chat",
        json={
            "message": "Where is my order?",
            "customer_id": ""
        }
    )

    assert response.status_code == 401


def test_rag_chat_response_contract():
    response = client.post(
        "/rag-chat",
        json={"message": "What is the refund policy?"}
    )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data["answer"], str)
    assert isinstance(data["sources"], list)

    assert len(data["sources"]) > 0

    source = data["sources"][0]

    assert isinstance(source["source"], str)
    assert isinstance(source["chunk_id"], int)
    assert isinstance(source["score"], float)




def test_health_endpoint_contract(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "status": "AgentTrace QA is running"
    }


def test_refund_check_boundary_zero_days(client):
    response = client.post(
        "/refund-check",
        json={"days_since_purchase": 0}
    )

    assert response.status_code == 200
    assert response.json()["eligible"] is True


def test_refund_check_boundary_eight_days(client):
    response = client.post(
        "/refund-check",
        json={"days_since_purchase": 8}
    )

    assert response.status_code == 200
    assert response.json()["eligible"] is False


def test_refund_check_missing_required_field(client):
    response = client.post(
        "/refund-check",
        json={}
    )

    assert response.status_code == 422
