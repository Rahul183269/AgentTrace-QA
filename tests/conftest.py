
import os

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    """Provide one reusable FastAPI test client."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def auth_headers(client):
    """Authenticate once and reuse the JWT in API tests."""

    username = os.environ.get("DEV_USERNAME")
    password = os.environ.get("DEV_PASSWORD")

    if not username or not password:
        pytest.fail(
            "DEV_USERNAME and DEV_PASSWORD must be configured "
            "for authenticated API tests."
        )

    response = client.post(
        "/auth/login",
        json={
            "username": username,
            "password": password,
        },
    )

    assert response.status_code == 200, (
        "Test user authentication failed."
    )

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }
