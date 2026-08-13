import redis.asyncio as aioredis

from app.core.config import settings

TOKEN_TTL_SECONDS = 60 * 60 * 24

_client: aioredis.Redis | None = None


def get_redis() -> aioredis.Redis:
    global _client
    if _client is None:
        _client = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    return _client


def token_key(client_id: str) -> str:
    return f"jwt:{client_id}"


async def save_token(client_id: str, token: str) -> None:
    await get_redis().set(token_key(client_id), token, ex=TOKEN_TTL_SECONDS)


async def load_token(client_id: str) -> str | None:
    return await get_redis().get(token_key(client_id))


async def delete_token(client_id: str) -> None:
    await get_redis().delete(token_key(client_id))
