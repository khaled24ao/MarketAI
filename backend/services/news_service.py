"""News Service for MarketAI application.

This module provides news search via duckduckgo-search with caching support.
"""

import logging
import time
from typing import Any

from duckduckgo_search import DDGS

from config import Config


class SimpleCache:
    """Simple in-memory cache with TTL support."""

    def __init__(self, ttl_seconds: int = 300) -> None:
        """Initialize the cache.

        Args:
            ttl_seconds: Time-to-live for cache entries in seconds.
        """
        self._cache: dict[str, tuple[Any, float]] = {}
        self._ttl = ttl_seconds

    def get(self, key: str) -> Any | None:
        """Get value from cache if not expired.

        Args:
            key: Cache key.

        Returns:
            Cached value or None if expired/not found.
        """
        if key in self._cache:
            value, timestamp = self._cache[key]
            if time.time() - timestamp < self._ttl:
                return value
            del self._cache[key]
        return None

    def set(self, key: str, value: Any) -> None:
        """Set value in cache.

        Args:
            key: Cache key.
            value: Value to cache.
        """
        self._cache[key] = (value, time.time())

    def clear(self) -> None:
        """Clear all cache entries."""
        self._cache.clear()


class NewsService:
    """Service for fetching news data."""

    def __init__(self, config: Config) -> None:
        """Initialize the news service.

        Args:
            config: Configuration object.
        """
        self._config = config
        self._enabled: bool = config.get("DDG_SEARCH_ENABLED", True)
        self._max_results: int = config.get("DDG_MAX_RESULTS", 10)
        self._logger = logging.getLogger(__name__)
        self._cache = SimpleCache(ttl_seconds=300)

        if self._enabled:
            self._client = DDGS()
        else:
            self._client = None

    @property
    def is_available(self) -> bool:
        """Check if news service is available.

        Returns:
            True if service is available, False otherwise.
        """
        return self._client is not None

    def get_stock_news(
        self, symbol: str, company: str | None = None
    ) -> list[dict[str, Any]]:
        """Get news for a stock symbol.

        Args:
            symbol: Stock symbol.
            company: Company name for search context.

        Returns:
            List of news articles.
        """
        cache_key = f"stock_news_{symbol}"
        cached = self._cache.get(cache_key)
        if cached is not None:
            self._logger.debug(f"Cache hit for news {symbol}")
            return cached

        if not self.is_available:
            return [{"error": "News service not enabled"}]

        self._logger.info(f"Fetching news for {symbol}")

        company_name = company or symbol
        queries = [
            f"{company_name} stock news today",
            f"{symbol} earnings forecast",
        ]

        all_results = []
        seen_titles = set()

        for query in queries:
            try:
                results = self._client.news(query, max_results=10)

                for r in results:
                    title = r.get("title", "")
                    if title and title not in seen_titles:
                        seen_titles.add(title)
                        all_results.append({
                            "title": title,
                            "snippet": r.get("body", "")[:200],
                            "url": r.get("url"),
                            "source": r.get("source"),
                            "date": r.get("date"),
                        })

            except Exception as e:
                self._logger.warning(f"Error searching news for query '{query}': {str(e)}")
                continue

        top_results = all_results[:5]
        self._cache.set(cache_key, top_results)
        self._logger.info(f"Successfully fetched {len(top_results)} news items for {symbol}")
        return top_results

    def search_news(self, query: str, max_results: int | None = None) -> dict[str, Any]:
        """Search news for a query.

        Args:
            query: Search query.
            max_results: Maximum number of results. Defaults to config value.

        Returns:
            Dictionary containing news results.
        """
        if not self.is_available:
            return {"error": "News service not enabled"}

        try:
            results = self._client.news(
                query,
                max_results=max_results or self._max_results,
            )

            return {
                "query": query,
                "results": [
                    {
                        "title": r.get("title"),
                        "url": r.get("url"),
                        "source": r.get("source"),
                        "date": r.get("date"),
                        "body": r.get("body"),
                    }
                    for r in results
                ],
            }

        except Exception as e:
            return {"error": str(e), "query": query}

    def search_symbol_news(self, symbol: str) -> dict[str, Any]:
        """Search news for a stock symbol.

        Args:
            symbol: Stock symbol.

        Returns:
            Dictionary containing news results.
        """
        news = self.get_stock_news(symbol)
        if "error" in news:
            return {"error": news[0].get("error")}

        return {
            "symbol": symbol,
            "results": news,
        }

    def clear_cache(self) -> None:
        """Clear the cache."""
        self._cache.clear()
        self._logger.info("Cache cleared")


def get_news_service(config: Config) -> NewsService:
    """Get news service instance.

    Args:
        config: Configuration object.

    Returns:
        NewsService instance.
    """
    return NewsService(config)