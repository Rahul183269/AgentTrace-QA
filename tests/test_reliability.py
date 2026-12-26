
import requests
import pytest

from app.reliability import post_with_retry


class FakeResponse:
    def __init__(self, status_code=200):
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(
                f"HTTP {self.status_code}"
            )


def test_successful_request(monkeypatch):
    calls = []

    def fake_post(*args, **kwargs):
        calls.append(kwargs)
        return FakeResponse(200)

    monkeypatch.setattr(
        "app.reliability.requests.post",
        fake_post,
    )

    response = post_with_retry(
        "http://example.com",
        json={"message": "hello"},
    )

    assert response.status_code == 200
    assert len(calls) == 1


def test_connection_error_retries(monkeypatch):
    calls = []

    def fake_post(*args, **kwargs):
        calls.append(kwargs)

        if len(calls) < 3:
            raise requests.ConnectionError("Temporary failure")

        return FakeResponse(200)

    monkeypatch.setattr(
        "app.reliability.requests.post",
        fake_post,
    )

    monkeypatch.setattr(
        "app.reliability.time.sleep",
        lambda delay: None,
    )

    response = post_with_retry(
        "http://example.com",
        json={"message": "hello"},
    )

    assert response.status_code == 200
    assert len(calls) == 3


def test_timeout_retries_exhausted(monkeypatch):
    calls = []

    def fake_post(*args, **kwargs):
        calls.append(kwargs)
        raise requests.Timeout("Request timed out")

    monkeypatch.setattr(
        "app.reliability.requests.post",
        fake_post,
    )

    monkeypatch.setattr(
        "app.reliability.time.sleep",
        lambda delay: None,
    )

    with pytest.raises(requests.Timeout):
        post_with_retry(
            "http://example.com",
            json={},
        )

    assert len(calls) == 3


def test_server_error_retries(monkeypatch):
    responses = iter([
        FakeResponse(503),
        FakeResponse(503),
        FakeResponse(200),
    ])

    calls = []

    def fake_post(*args, **kwargs):
        calls.append(kwargs)
        return next(responses)

    monkeypatch.setattr(
        "app.reliability.requests.post",
        fake_post,
    )

    monkeypatch.setattr(
        "app.reliability.time.sleep",
        lambda delay: None,
    )

    response = post_with_retry(
        "http://example.com",
        json={},
    )

    assert response.status_code == 200
    assert len(calls) == 3


def test_client_error_is_not_retried(monkeypatch):
    calls = []

    def fake_post(*args, **kwargs):
        calls.append(kwargs)
        return FakeResponse(400)

    monkeypatch.setattr(
        "app.reliability.requests.post",
        fake_post,
    )

    with pytest.raises(requests.HTTPError):
        post_with_retry(
            "http://example.com",
            json={},
        )

    assert len(calls) == 1


def test_invalid_retry_configuration():
    with pytest.raises(ValueError):
        post_with_retry(
            "http://example.com",
            json={},
            max_attempts=0,
        )
