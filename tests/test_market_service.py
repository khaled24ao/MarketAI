"""Unit tests for Market Service."""

import pytest
from unittest.mock import Mock, patch, MagicMock

from backend.services.market_service import (
    MarketService,
    SimpleCache,
    get_market_service,
)
from config import Config


class TestSimpleCache:
    """Test cases for SimpleCache."""

    def test_cache_set_and_get(self):
        """Test cache set and get operations."""
        cache = SimpleCache(ttl_seconds=60)
        cache.set("key1", "value1")
        assert cache.get("key1") == "value1"

    def test_cache_miss(self):
        """Test cache miss returns None."""
        cache = SimpleCache(ttl_seconds=60)
        assert cache.get("nonexistent") is None

    def test_cache_expiration(self):
        """Test cache expiration."""
        cache = SimpleCache(ttl_seconds=0)
        cache.set("key1", "value1")
        import time
        time.sleep(0.1)
        assert cache.get("key1") is None

    def test_cache_clear(self):
        """Test cache clear."""
        cache = SimpleCache(ttl_seconds=60)
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        cache.clear()
        assert cache.get("key1") is None
        assert cache.get("key2") is None


class TestMarketService:
    """Test cases for MarketService."""

    @pytest.fixture
    def mock_config(self):
        """Create mock config."""
        config = MagicMock()
        config.YFINANCE_ENABLED = True
        config.get.side_effect = lambda k, d=None: getattr(config, k, d)
        return config

    @pytest.fixture
    def market_service(self, mock_config):
        """Create market service instance."""
        return MarketService(mock_config)

    def test_is_available(self, market_service):
        """Test service availability check."""
        assert market_service.is_available is True

    def test_get_stock_data_disabled(self, mock_config):
        """Test get stock data when service disabled."""
        mock_config.YFINANCE_ENABLED = False
        service = MarketService(mock_config)
        result = service.get_stock_data("AAPL")
        assert "error" in result
        assert result["error"] == "Market service not enabled"

    @patch("backend.services.market_service.yf.Ticker")
    def test_get_stock_data_success(self, mock_ticker, market_service):
        """Test successful stock data fetch."""
        mock_info = {
            "longName": "Apple Inc.",
            "sector": "Technology",
            "currentPrice": 150.0,
            "regularMarketChange": 2.5,
            "regularMarketChangePercent": 1.5,
            "volume": 50000000,
            "marketCap": 3000000000000,
            "fiftyTwoWeekHigh": 160.0,
            "fiftyTwoWeekLow": 120.0,
            "trailingPE": 25.0,
            "trailingEps": 6.0,
            "industry": "Consumer Electronics",
        }
        
        mock_ticker_instance = MagicMock()
        mock_ticker_instance.info = mock_info
        mock_ticker.return_value = mock_ticker_instance
        
        result = market_service.get_stock_data("AAPL")
        
        assert result["symbol"] == "AAPL"
        assert result["company_name"] == "Apple Inc."
        assert result["current_price"] == 150.0

    @patch("backend.services.market_service.yf.Ticker")
    def test_get_stock_data_error(self, mock_ticker, market_service):
        """Test stock data fetch error handling."""
        mock_ticker.side_effect = Exception("Network error")
        
        result = market_service.get_stock_data("INVALID")
        
        assert "error" in result

    @patch("backend.services.market_service.yf.Ticker")
    def test_get_price_history(self, mock_ticker, market_service):
        """Test price history fetch."""
        mock_history = MagicMock()
        mock_history.empty = False
        mock_history.iterrows = lambda: iter([
            ("2024-01-01", {"Open": 100, "High": 105, "Low": 99, "Close": 103, "Volume": 1000000}),
            ("2024-01-02", {"Open": 103, "High": 108, "Low": 102, "Close": 106, "Volume": 1100000}),
        ])
        
        mock_ticker_instance = MagicMock()
        mock_ticker_instance.history.return_value = mock_history
        mock_ticker.return_value = mock_ticker_instance
        
        result = market_service.get_price_history("AAPL", "1mo")
        
        assert isinstance(result, list)

    @patch("backend.services.market_service.yf.Ticker")
    def test_get_multiple_stocks(self, mock_ticker, market_service):
        """Test multiple stocks fetch."""
        mock_info = {
            "longName": "Apple Inc.",
            "currentPrice": 150.0,
            "regularMarketChange": 2.5,
            "regularMarketChangePercent": 1.5,
            "volume": 50000000,
            "marketCap": 3000000000000,
            "trailingPE": 25.0,
        }
        
        mock_ticker_instance = MagicMock()
        mock_ticker_instance.info = mock_info
        mock_ticker.return_value = mock_ticker_instance
        
        result = market_service.get_multiple_stocks(["AAPL", "GOOGL"])
        
        assert isinstance(result, list)
        assert len(result) == 2

    def test_get_market_service_factory(self, mock_config):
        """Test factory function."""
        service = get_market_service(mock_config)
        assert isinstance(service, MarketService)
        assert service.is_available is True

    def test_clear_cache(self, market_service):
        """Test cache clear."""
        market_service.clear_cache()
        # Should not raise any exception