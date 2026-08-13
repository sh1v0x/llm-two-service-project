import pytest
from jose import jwt as jose_jwt

from app.core.config import settings
from app.core.jwt import TokenExpiredError, TokenValidationError, decode_token
from tests.conftest import make_token


def test_decode_valid_token():
    token = make_token(sub="15", role="user")
    payload = decode_token(token)
    assert payload["sub"] == "15"
    assert payload["role"] == "user"


def test_decode_expired_token_raises():
    token = make_token(expires_in_minutes=-5)
    with pytest.raises(TokenExpiredError):
        decode_token(token)


def test_decode_token_wrong_signature_raises():
    token = jose_jwt.encode({"sub": "1"}, "wrong_secret", algorithm=settings.JWT_ALG)
    with pytest.raises(TokenValidationError):
        decode_token(token)


def test_decode_token_without_sub_raises():
    token = jose_jwt.encode(
        {"role": "user"}, settings.JWT_SECRET, algorithm=settings.JWT_ALG
    )
    with pytest.raises(TokenValidationError):
        decode_token(token)


def test_decode_garbage_raises():
    with pytest.raises(TokenValidationError):
        decode_token("garbage")
