__all__ = ["try_start_integration", "finish_integration"]

from infrastructure.redis_client import get_redis_client

_INTEGRATION_LOCK_KEY = "integration:tenders:running"
# запас на случай аварийного завершения воркера без снятия лока
_LOCK_TTL_SECONDS = 2 * 60 * 60


async def try_start_integration() -> bool:
    """Атомарно пометить интеграцию как запущенную. True, если лок получен (интеграция ещё не шла)."""
    client = get_redis_client()
    try:
        acquired = await client.set(_INTEGRATION_LOCK_KEY, "1", nx=True, ex=_LOCK_TTL_SECONDS)
        return bool(acquired)
    finally:
        await client.aclose()


async def finish_integration() -> None:
    client = get_redis_client()
    try:
        await client.delete(_INTEGRATION_LOCK_KEY)
    finally:
        await client.aclose()
