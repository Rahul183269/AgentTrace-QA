import os

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_login_success():
    response = client.post(
        "/auth/login",
        json={
            "username": os.environ["DEV_USERNAME"],
            "password": os.environ["DEV_PASSWORD"]
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_invalid_password():
    response = client.post(
        "/auth/login",
        json={
            "username": os.environ["DEV_USERNAME"],
            "password": "WrongPassword123!"
        }
    )

    assert response.status_code == 401


def test_profile_without_token():
    response = client.get("/auth/me")

    assert response.status_code == 401


def test_profile_with_valid_token():
    login = client.post(
        "/auth/login",
        json={
            "username": os.environ["DEV_USERNAME"],
            "password": os.environ["DEV_PASSWORD"]
        }
    )

    token = login.json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["username"] == os.environ["DEV_USERNAME"]