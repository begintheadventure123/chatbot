from redis import Redis

from backend.core.config import Settings


def build_redis_client(settings: Settings) -> Redis | None:
    if not settings.redis_host:
        return None
    return Redis(
        host=settings.redis_host,
        port=settings.redis_port,
        db=settings.redis_db,
        password=settings.redis_password,
        decode_responses=True,
        socket_timeout=2,
        socket_connect_timeout=2,
    )
