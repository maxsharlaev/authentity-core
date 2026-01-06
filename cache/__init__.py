"""
Cache module for Redis integration.
"""
from cache.redis_client import (
    get_redis,
    close_redis,
    get_cache,
    set_cache,
    delete_cache,
    delete_cache_pattern
)

__all__ = [
    "get_redis",
    "close_redis",
    "get_cache",
    "set_cache",
    "delete_cache",
    "delete_cache_pattern",
]


