
from datetime import timedelta

import jwt
import pytest

from app.auth import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)


def test_password_hash_and_verify():
    hashed = hash_password("TestPassword123!")

    assert hashed != "TestPassword123!"
    assert verify_password("TestPassword123!", hashed)
    assert not verify_password("WrongPassword!", hashed)


def test_create_and_decode_access_token():
    token = create_access_token({"sub": "CUST001"})

    payload = decode_access_token(token)

    assert payload["sub"] == "CUST001"
    assert "exp" in payload


def test_expired_token_is_rejected():
    token = create_access_token(
        {"sub": "CUST001"},
        expires_delta=timedelta(seconds=-1)
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)


def test_invalid_token_is_rejected():
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token("invalid.token.value")
