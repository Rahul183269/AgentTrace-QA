
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


class MockProvider:
    def generate_structured(self, **kwargs):
        response_model = kwargs["response_model"]

        return response_model(
            category="shipping",
            answer="Your order is on the way.",
            confidence=0.95,
            requires_human=False,
        )

    def generate_stream(self, **kwargs):
        yield "Your "
        yield "order "
        yield "is on the way."


def test_structured_chat_endpoint(monkeypatch):
    monkeypatch.setattr(
        "app.main.OllamaProvider",
        lambda: MockProvider(),
    )

    response = client.post(
        "/chat/structured",
        json={"message": "Where is my order?"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["category"] == "shipping"
    assert data["answer"] == "Your order is on the way."
    assert data["confidence"] == 0.95
    assert data["requires_human"] is False


def test_streaming_chat_endpoint(monkeypatch):
    monkeypatch.setattr(
        "app.main.OllamaProvider",
        lambda: MockProvider(),
    )

    response = client.post(
        "/chat/stream",
        json={"message": "Where is my order?"},
    )

    assert response.status_code == 200
    assert response.text == "Your order is on the way."
    assert response.headers["content-type"].startswith("text/plain")


def test_structured_chat_rejects_empty_message():
    response = client.post(
        "/chat/structured",
        json={"message": ""},
    )

    assert response.status_code == 422


def test_streaming_chat_rejects_empty_message():
    response = client.post(
        "/chat/stream",
        json={"message": ""},
    )

    assert response.status_code == 422
