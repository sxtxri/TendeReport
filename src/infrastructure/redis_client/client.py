__all__ = ["get_redis_client"]

from redis.asyncio import Redis

from config import settings


def get_redis_client() -> Redis:
    # без кэширования: клиент создаёт asyncio.Lock и соединения, привязанные
    # к текущему event loop, а вызывающий код (FastAPI-хендлер, Celery-таск
    # через отдельные asyncio.run()) может работать в разных loop'ах
    return Redis.from_url(settings.celery.BROKER_URL)
