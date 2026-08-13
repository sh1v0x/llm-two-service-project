from datetime import UTC, datetime, timedelta

import fakeredis
import pytest
from httpx import ASGITransport, AsyncClient
from jose import jwt

import app.infra.redis as redis_infra
from app.core.config import settings
from app.main import app


@pytest.fixture(autouse=True)
def fake_redis():
    client = fakeredis.FakeAsyncRedis(decode_responses=True)
    redis_infra._client = client
    yield client
    redis_infra._client = None


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as http_client:
        yield http_client


def make_token(sub: str = "1", role: str = "user", expires_in_minutes: int = 60) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": sub,
        "role": role,
        "iat": int(now.timestamp()),
        "exp": now + timedelta(minutes=expires_in_minutes),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)
