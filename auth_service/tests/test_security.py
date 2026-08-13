from datetime import UTC, datetime, timedelta

import pytest
from jose import jwt

from app.core.config import settings
from app.core.exceptions import InvalidTokenError, TokenExpiredError
from app.core.security import (
    create_access_token,
    decode_token,
    hash_password,
    verify_password,
)


def test_hash_password_returns_different_string():
    hashed = hash_password("secret123")
    assert hashed != "secret123"
    assert hashed.startswith("$2b$")


def test_verify_password_success():
    hashed = hash_password("secret123")
    assert verify_password("secret123", hashed) is True


def test_verify_password_failure():
    hashed = hash_password("secret123")
    assert verify_password("wrong_password", hashed) is False


def test_create_access_token_contains_required_claims():
    token = create_access_token(sub="42", role="user")
    payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALG])
    assert payload["sub"] == "42"
    assert payload["role"] == "user"
    assert "iat" in payload
    assert "exp" in payload


def test_decode_token_roundtrip():
    token = create_access_token(sub="7", role="admin")
    payload = decode_token(token)
    assert payload["sub"] == "7"
    assert payload["role"] == "admin"


def test_decode_token_invalid_signature():
    token = jwt.encode({"sub": "1"}, "another_secret", algorithm=settings.JWT_ALG)
    with pytest.raises(InvalidTokenError):
        decode_token(token)


def test_decode_token_expired():
    expired = jwt.encode(
        {
            "sub": "1",
            "role": "user",
            "exp": datetime.now(UTC) - timedelta(minutes=5),
        },
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALG,
    )
    with pytest.raises(TokenExpiredError):
        decode_token(expired)


def test_decode_token_garbage():
    with pytest.raises(InvalidTokenError):
        decode_token("not-a-jwt-at-all")
