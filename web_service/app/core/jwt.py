from jose import ExpiredSignatureError, JWTError, jwt

from app.core.config import settings


class TokenValidationError(Exception):
    pass


class TokenExpiredError(TokenValidationError):
    pass


def decode_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALG])
    except ExpiredSignatureError as exc:
        raise TokenExpiredError("Token has expired") from exc
    except JWTError as exc:
        raise TokenValidationError("Invalid token") from exc
    if not payload.get("sub"):
        raise TokenValidationError("Token has no sub claim")
    return payload
