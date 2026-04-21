"""Market Service for MarketAI application.

This module provides stock market data via yfinance with caching support.
"""

import logging
import time
from typing import Any

import yfinance as yf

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


class MarketService:
    """Service for fetching stock market data."""

    def __init__(self, config: Config) -> None:
        """Initialize the market service.

        Args:
            config: Configuration object.
        """
        self._config = config
        self._enabled: bool = config.get("YFINANCE_ENABLED", True)
        self._logger = logging.getLogger(__name__)
        self._cache = SimpleCache(ttl_seconds=300)

    @property
    def is_available(self) -> bool:
        """Check if market service is available.

        Returns:
            True if service is available, False otherwise.
        """
        return self._enabled

    def get_stock_data(self, symbol: str) -> dict[str, Any]:
        """Get comprehensive stock data for a symbol.

        Args:
            symbol: Stock symbol.

        Returns:
            Dictionary containing stock data.
        """
        cache_key = f"stock_data_{symbol}"
        cached = self._cache.get(cache_key)
        if cached is not None:
            self._logger.debug(f"Cache hit for {symbol}")
            return cached

        if not self.is_available:
            return {"error": "Market service not enabled"}

        self._logger.info(f"Fetching stock data for {symbol}")

        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info

            stock_data = {
                "symbol": symbol.upper(),
                "company_name": info.get("longName", info.get("shortName")),
                "sector": info.get("sector"),
                "industry": info.get("industry"),
                "current_price": info.get("currentPrice"),
                "previous_close": info.get("previousClose"),
                "change": info.get("regularMarketChange"),
                "change_percent": info.get("regularMarketChangePercent"),
                "volume": info.get("volume"),
                "average_volume": info.get("averageVolume"),
                "market_cap": info.get("marketCap"),
                "fifty_two_week_high": info.get("fiftyTwoWeekHigh"),
                "fifty_two_week_low": info.get("fiftyTwoWeekLow"),
                "pe_ratio": info.get("trailingPE"),
                "forward_pe": info.get("forwardPE"),
                "eps": info.get("trailingEps"),
                "earnings_date": info.get("earningsTimestamp"),
                "dividend_yield": info.get("dividendYield"),
                "ex_dividend_date": info.get("exDividendDate"),
                "target_mean_price": info.get("targetMeanPrice"),
                "recommendation": info.get("recommendationKey"),
                "analysis_count": info.get("numberOfAnalystOpinions"),
            }

            self._cache.set(cache_key, stock_data)
            self._logger.info(f"Successfully fetched stock data for {symbol}")
            return stock_data

        except Exception as e:
            self._logger.error(f"Error fetching stock data for {symbol}: {str(e)}")
            return {"error": str(e), "symbol": symbol}

    def get_price_history(
        self, symbol: str, period: str = "1mo"
    ) -> list[dict[str, Any]]:
        """Get price history for a symbol.

        Args:
            symbol: Stock symbol.
            period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y).

        Returns:
            List of price history dictionaries.
        """
        cache_key = f"price_history_{symbol}_{period}"
        cached = self._cache.get(cache_key)
        if cached is not None:
            self._logger.debug(f"Cache hit for {symbol} {period}")
            return cached

        if not self.is_available:
            return [{"error": "Market service not enabled"}]

        self._logger.info(f"Fetching price history for {symbol}, period: {period}")

        try:
            ticker = yf.Ticker(symbol)
            history = ticker.history(period=period)

            if history.empty:
                return []

            history_list = []
            for idx, row in history.iterrows():
                history_list.append({
                    "date": idx.isoformat() if hasattr(idx, "isoformat") else str(idx),
                    "open": float(row["Open"]) if row["Open"] is not None else None,
                    "high": float(row["High"]) if row["High"] is not None else None,
                    "low": float(row["Low"]) if row["Low"] is not None else None,
                    "close": float(row["Close"]) if row["Close"] is not None else None,
                    "volume": int(row["Volume"]) if row["Volume"] is not None else None,
                })

            max_points = 100
            if len(history_list) > max_points:
                step = len(history_list) // max_points
                history_list = history_list[::step][:max_points]

            self._cache.set(cache_key, history_list)
            self._logger.info(f"Successfully fetched {len(history_list)} data points for {symbol}")
            return history_list

        except Exception as e:
            self._logger.error(f"Error fetching price history for {symbol}: {str(e)}")
            return [{"error": str(e), "symbol": symbol}]

    def get_multiple_stocks(self, symbols: list[str]) -> list[dict[str, Any]]:
        """Get basic data for multiple stocks.

        Args:
            symbols: List of stock symbols.

        Returns:
            List of stock summaries.
        """
        self._logger.info(f"Fetching data for {len(symbols)} stocks")

        results = []
        for symbol in symbols:
            cache_key = f"stock_summary_{symbol}"
            cached = self._cache.get(cache_key)
            if cached is not None:
                results.append(cached)
                continue

            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info

                summary = {
                    "symbol": symbol.upper(),
                    "company_name": info.get("longName", info.get("shortName")),
                    "current_price": info.get("currentPrice"),
                    "change": info.get("regularMarketChange"),
                    "change_percent": info.get("regularMarketChangePercent"),
                    "volume": info.get("volume"),
                    "market_cap": info.get("marketCap"),
                    "pe_ratio": info.get("trailingPE"),
                }

                self._cache.set(cache_key, summary)
                results.append(summary)

            except Exception as e:
                self._logger.warning(f"Error fetching data for {symbol}: {str(e)}")
                results.append({
                    "symbol": symbol.upper(),
                    "error": str(e),
                })

        self._logger.info(f"Successfully fetched data for {len(symbols)} stocks")
        return results

    def get_quote(self, symbol: str) -> dict[str, Any]:
        """Get real-time quote for a symbol.

        Args:
            symbol: Stock symbol.

        Returns:
            Dictionary containing quote data.
        """
        stock_data = self.get_stock_data(symbol)
        if "error" in stock_data:
            return stock_data

        return {
            "symbol": stock_data.get("symbol"),
            "price": stock_data.get("current_price"),
            "change": stock_data.get("change"),
            "change_percent": stock_data.get("change_percent"),
            "volume": stock_data.get("volume"),
            "high": stock_data.get("fifty_two_week_high"),
            "low": stock_data.get("fifty_two_week_low"),
            "market_cap": stock_data.get("market_cap"),
        }

    def get_historical(self, symbol: str, period: str = "1mo") -> dict[str, Any]:
        """Get historical data for a symbol.

        Args:
            symbol: Stock symbol.
            period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 5y, max).

        Returns:
            Dictionary containing historical data.
        """
        history = self.get_price_history(symbol, period)
        return {
            "symbol": symbol,
            "period": period,
            "data": history,
        }

    def search_symbols(self, query: str) -> dict[str, Any]:
        """Search for stock symbols.

        Args:
            query: Search query.

        Returns:
            Dictionary containing search results.
        """
        if not self.is_available:
            return {"error": "Market service not enabled"}

        try:
            tickers = yf.Search(query).symbol

            return {
                "query": query,
                "results": tickers,
            }

        except Exception as e:
            return {"error": str(e)}

    def clear_cache(self) -> None:
        """Clear the cache."""
        self._cache.clear()
        self._logger.info("Cache cleared")


def get_market_service(config: Config) -> MarketService:
    """Get market service instance.

    Args:
        config: Configuration object.

    Returns:
        MarketService instance.
    """
    return MarketService(config)