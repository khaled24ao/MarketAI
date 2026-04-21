"""Redis Cache Service for MarketAI.

This module provides distributed caching using Redis with support for
pub/sub messaging and rate limiting.
"""

import json
import logging
import os
from typing import Any, Callable

import redis

from config import Config


class RedisCache:
    """Distributed cache using Redis."""

    def __init__(self, config: Config) -> None:
        """Initialize Redis cache.

        Args:
            config: Configuration object.
        """
        self._config = config
        self._logger = logging.getLogger(__name__)
        
        redis_host = os.getenv("REDIS_HOST", "localhost")
        redis_port = int(os.getenv("REDIS_PORT", "6379"))
        redis_db = int(os.getenv("REDIS_DB", "0"))
        
        try:
            self._client = redis.Redis(
                host=redis_host,
                port=redis_port,
                db=redis_db,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5,
            )
            self._client.ping()
            self._logger.info(f"Connected to Redis at {redis_host}:{redis_port}")
            self._available = True
        except redis.ConnectionError as e:
            self._logger.warning(f"Redis unavailable: {e}. Using fallback cache.")
            self._client = None
            self._available = False

    @property
    def is_available(self) -> bool:
        """Check if Redis is available."""
        return self._available

    def get(self, key: str) -> Any | None:
        """Get value from cache.

        Args:
            key: Cache key.

        Returns:
            Cached value or None.
        """
        if not self._available:
            return None
            
        try:
            value = self._client.get(key)
            if value:
                return json.loads(value)
        except (redis.RedisError, json.JSONDecodeError) as e:
            self._logger.warning(f"Cache get error: {e}")
        
        return None

    def set(self, key: str, value: Any, ttl: int = 300) -> bool:
        """Set value in cache.

        Args:
            key: Cache key.
            value: Value to cache.
            ttl: Time-to-live in seconds.

        Returns:
            True if successful.
        """
        if not self._available:
            return False
            
        try:
            serialized = json.dumps(value)
            return self._client.setex(key, ttl, serialized)
        except (redis.RedisError, TypeError) as e:
            self._logger.warning(f"Cache set error: {e}")
            return False

    def delete(self, key: str) -> bool:
        """Delete value from cache.

        Args:
            key: Cache key.

        Returns:
            True if successful.
        """
        if not self._available:
            return False
            
        try:
            return bool(self._client.delete(key))
        except redis.RedisError as e:
            self._logger.warning(f"Cache delete error: {e}")
            return False

    def clear_pattern(self, pattern: str) -> int:
        """Clear all keys matching pattern.

        Args:
            pattern: Key pattern (e.g., "stock:*").

        Returns:
            Number of keys deleted.
        """
        if not self._available:
            return 0
            
        try:
            keys = self._client.keys(pattern)
            if keys:
                return self._client.delete(*keys)
        except redis.RedisError as e:
            self._logger.warning(f"Cache clear error: {e}")
        
        return 0

    def get_or_set(self, key: str, fn: Callable[[], Any], ttl: int = 300) -> Any:
        """Get from cache or compute and cache.

        Args:
            key: Cache key.
            fn: Function to compute value if not cached.
            ttl: Time-to-live in seconds.

        Returns:
            Cached or computed value.
        """
        cached = self.get(key)
        if cached is not None:
            self._logger.debug(f"Cache hit: {key}")
            return cached
        
        self._logger.debug(f"Cache miss: {key}")
        value = fn()
        self.set(key, value, ttl)
        return value


class RateLimiter:
    """Rate limiter using Redis."""

    def __init__(self, cache: RedisCache) -> None:
        """Initialize rate limiter.

        Args:
            cache: Redis cache instance.
        """
        self._cache = cache
        self._logger = logging.getLogger(__name__)

    def is_allowed(
        self,
        identifier: str,
        limit: int,
        window: int,
    ) -> tuple[bool, int]:
        """Check if request is allowed.

        Args:
            identifier: Unique identifier (e.g., IP address).
            limit: Maximum requests per window.
            window: Time window in seconds.

        Returns:
            Tuple of (is_allowed, remaining_requests).
        """
        key = f"ratelimit:{identifier}"
        
        try:
            current = self._cache.get(key) or 0
            
            if current >= limit:
                self._logger.warning(f"Rate limit exceeded: {identifier}")
                return False, 0
            
            new_value = current + 1
            self._cache.set(key, new_value, window)
            return True, limit - new_value
            
        except Exception as e:
            self._logger.warning(f"Rate limiter error: {e}")
            return True, limit

    def reset(self, identifier: str) -> bool:
        """Reset rate limit for identifier."""
        key = f"ratelimit:{identifier}"
        return self._cache.delete(key)


class PubSubManager:
    """Pub/Sub manager for real-time updates."""

    def __init__(self, cache: RedisCache) -> None:
        """Initialize pub/sub manager.

        Args:
            cache: Redis cache instance.
        """
        self._cache = cache
        self._pubsub = None
        self._logger = logging.getLogger(__name__)

    def publish(self, channel: str, message: Any) -> int:
        """Publish message to channel.

        Args:
            channel: Channel name.
            message: Message to publish.

        Returns:
            Number of subscribers.
        """
        if not self._cache.is_available:
            return 0
            
        try:
            return self._cache._client.publish(channel, json.dumps(message))
        except redis.RedisError as e:
            self._logger.warning(f"Publish error: {e}")
            return 0

    def subscribe(self, channel: str) -> None:
        """Subscribe to channel.

        Args:
            channel: Channel name.
        """
        if not self._cache.is_available:
            return
            
        self._pubsub = self._cache._client.pubsub()
        self._pubsub.subscribe(channel)

    def get_message(self) -> Any | None:
        """Get next message from subscription."""
        if not self._pubsub:
            return None
            
        try:
            message = self._pubsub.get_message(ignore_subscribe_messages=True, timeout=1)
            if message and message["type"] == "message":
                return json.loads(message["data"])
        except (redis.RedisError, json.JSONDecodeError):
            pass
        
        return None


def get_redis_cache(config: Config) -> RedisCache:
    """Get Redis cache instance.

    Args:
        config: Configuration object.

    Returns:
        RedisCache instance.
    """
    return RedisCache(config)