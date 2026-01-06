"""
Redis client for caching with graceful degradation.
"""
import json
import logging
import asyncio
from typing import Optional, Any
from datetime import timedelta
import redis.asyncio as aioredis
from redis.exceptions import RedisError, ConnectionError as RedisConnectionError
from config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)

# Global Redis connection pool
_redis_client: Optional[aioredis.Redis] = None
_redis_available: bool = False
_redis_initialized: bool = False


async def get_redis() -> Optional[aioredis.Redis]:
    """
    Get Redis client (singleton pattern) with graceful degradation.
    
    Returns:
        Redis client instance or None if Redis is disabled/unavailable
    """
    global _redis_client, _redis_available, _redis_initialized
    
    # If Redis is disabled in config, return None immediately
    if not settings.REDIS_ENABLED:
        if not _redis_initialized:
            logger.info("Redis is disabled via REDIS_ENABLED=false")
            _redis_initialized = True
        return None
    
    # If already initialized and unavailable, return None
    if _redis_initialized and not _redis_available:
        return None
    
    # Try to initialize connection
    if _redis_client is None and not _redis_initialized:
        try:
            _redis_client = aioredis.from_url(
                settings.redis_url,
                encoding="utf-8",
                decode_responses=True,
                max_connections=50,
                socket_connect_timeout=2,  # Quick timeout for connection
                socket_timeout=2,  # Quick timeout for operations
                retry_on_timeout=False,
                health_check_interval=30
            )
            # Test connection with ping
            await asyncio.wait_for(_redis_client.ping(), timeout=2)
            _redis_available = True
            logger.info("Redis connection established successfully")
        except (RedisConnectionError, RedisError, asyncio.TimeoutError, Exception) as e:
            # Redis unavailable - disable caching gracefully
            _redis_available = False
            _redis_client = None
            logger.warning(f"Redis unavailable, caching disabled: {e}")
            logger.info("Application will continue without Redis caching")
        finally:
            _redis_initialized = True
    
    return _redis_client if _redis_available else None


async def close_redis():
    """
    Close Redis connection (safe - handles errors gracefully).
    """
    global _redis_client, _redis_available, _redis_initialized
    
    if _redis_client and _redis_available:
        try:
            await _redis_client.close()
            logger.info("Redis connection closed")
        except Exception as e:
            logger.warning(f"Error closing Redis connection: {e}")
        finally:
            _redis_client = None
            _redis_available = False
            _redis_initialized = False


async def get_cache(key: str) -> Optional[Any]:
    """
    Get value from cache (safe - returns None if Redis unavailable).
    
    Args:
        key: Cache key
        
    Returns:
        Cached value or None if not found/unavailable
    """
    # If caching is disabled, return None immediately
    if not settings.CACHE_ENABLED:
        return None
    
    try:
        redis_client = await get_redis()
        if redis_client is None:
            return None
        
        value = await redis_client.get(key)
        
        if value is None:
            return None
        
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value
    except (RedisError, Exception) as e:
        # Redis error - return None (graceful degradation)
        logger.debug(f"Cache get error (key={key}): {e}")
        return None


async def set_cache(
    key: str,
    value: Any,
    expire_seconds: Optional[int] = None
) -> bool:
    """
    Set value in cache (safe - returns False if Redis unavailable).
    
    Args:
        key: Cache key
        value: Value to cache
        expire_seconds: Expiration time in seconds
        
    Returns:
        True if successful, False if Redis unavailable
    """
    # If caching is disabled, return False immediately
    if not settings.CACHE_ENABLED:
        return False
    
    try:
        redis_client = await get_redis()
        if redis_client is None:
            return False
        
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        
        if expire_seconds:
            await redis_client.setex(key, expire_seconds, value)
        else:
            await redis_client.set(key, value)
        
        return True
    except (RedisError, Exception) as e:
        # Redis error - return False (graceful degradation)
        logger.debug(f"Cache set error (key={key}): {e}")
        return False


async def delete_cache(key: str) -> bool:
    """
    Delete value from cache (safe - returns False if Redis unavailable).
    
    Args:
        key: Cache key
        
    Returns:
        True if deleted, False if Redis unavailable
    """
    # If caching is disabled, return False immediately
    if not settings.CACHE_ENABLED:
        return False
    
    try:
        redis_client = await get_redis()
        if redis_client is None:
            return False
        
        result = await redis_client.delete(key)
        return result > 0
    except (RedisError, Exception) as e:
        # Redis error - return False (graceful degradation)
        logger.debug(f"Cache delete error (key={key}): {e}")
        return False


async def delete_cache_pattern(pattern: str) -> int:
    """
    Delete all keys matching pattern (safe - returns 0 if Redis unavailable).
    
    Args:
        pattern: Key pattern (e.g., "token:*")
        
    Returns:
        Number of deleted keys (0 if Redis unavailable)
    """
    # If caching is disabled, return 0 immediately
    if not settings.CACHE_ENABLED:
        return 0
    
    try:
        redis_client = await get_redis()
        if redis_client is None:
            return 0
        
        keys = []
        async for key in redis_client.scan_iter(match=pattern):
            keys.append(key)
        
        if keys:
            return await redis_client.delete(*keys)
        
        return 0
    except (RedisError, Exception) as e:
        # Redis error - return 0 (graceful degradation)
        logger.debug(f"Cache delete pattern error (pattern={pattern}): {e}")
        return 0


