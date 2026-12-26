
import os


def test_login_success(client):
    response = client.post(
        "/auth/login",
        json={
            "username": os.environ["DEV_USERNAME"],
            "password": os.environ["DEV_PASSWORD"],
        },
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_invalid_password(client):
    response = client.post(
        "/auth/login",
        json={
            "username": os.environ["DEV_USERNAME"],
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401


def test_profile_without_token(client):
    response = client.get("/auth/me")

    assert response.status_code == 401


def test_profile_with_valid_token(client, auth_headers):
    response = client.get(
        "/auth/me",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["username"] == os.environ["DEV_USERNAME"]
