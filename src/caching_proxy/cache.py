import json
from functools import wraps

import redis
from redis.exceptions import RedisError

from .exceptions import CacheUnavailableError

redis_cache = redis.Redis(host="127.0.0.1", port=6379, db=0)


def _redis_key(key: tuple[str, str]) -> str:
    return "proxy:" + json.dumps(key, separators=(",", ":"))


def redis_operation(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)

        except RedisError as exc:
            raise CacheUnavailableError() from exc

    return wrapper


@redis_operation
def cache_response(
    key: tuple[str, str], response: tuple[bytes, int, dict[str, str]]
) -> None:
    """Cache a response in Redis under the given key."""
    redis_key = _redis_key(key)
    body, status, headers = response

    with redis_cache.pipeline() as pipe:
        pipe.hset(
            redis_key,
            mapping={
                "body": body,
                "status": status,
                "headers": json.dumps(headers),
            },
        )
        pipe.expire(redis_key, 300)
        pipe.execute()


@redis_operation
def get_cached_response(
    key: tuple[str, str],
) -> tuple[bytes, int, dict[str, str]] | None:
    """Return the cached response for key, or None when it does not exist."""
    data = redis_cache.hgetall(_redis_key(key))

    if not data:
        return None

    return (
        data[b"body"],
        int(data[b"status"]),
        json.loads(data[b"headers"]),
    )


@redis_operation
def clear_cache() -> None:
    """Remove all proxy cache entries from Redis."""
    for redis_key in redis_cache.scan_iter(match="proxy:*"):
        redis_cache.delete(redis_key)


@redis_operation
def check_connection() -> None:
    """Check that Redis is available."""
    redis_cache.ping()
