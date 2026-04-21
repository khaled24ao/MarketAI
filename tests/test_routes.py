"""Unit tests for API Routes."""

import pytest
from unittest.mock import Mock, patch, MagicMock
from flask import Flask


@pytest.fixture
def app():
    """Create test Flask app."""
    from backend.app import create_app
    app = create_app("testing")
    app.config["TESTING"] = True
    return app


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Create CLI runner."""
    return app.test_cli_runner()


class TestStockRoutes:
    """Test cases for Stock API endpoints."""

    @patch("backend.services.market_service.yf.Ticker")
    def test_get_stock(self, mock_ticker, client):
        """Test GET /api/v1/stock/<symbol>."""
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
        
        response = client.get("/api/v1/stock/AAPL")
        
        assert response.status_code in [200, 404]

    def test_get_stock_invalid_symbol(self, client):
        """Test GET with invalid symbol."""
        response = client.get("/api/v1/stock/123")
        assert response.status_code == 400

    def test_get_stock_empty_symbol(self, client):
        """Test GET with empty symbol."""
        response = client.get("/api/v1/stock/")
        assert response.status_code == 404

    @patch("backend.services.market_service.yf.Ticker")
    def test_get_history(self, mock_ticker, client):
        """Test GET /api/v1/stock/<symbol>/history."""
        mock_history = MagicMock()
        mock_history.empty = False
        mock_history.iterrows = lambda: iter([
            ("2024-01-01", {"Open": 100, "High": 105, "Low": 99, "Close": 103, "Volume": 1000000}),
            ("2024-01-02", {"Open": 103, "High": 108, "Low": 102, "Close": 106, "Volume": 1100000}),
        ])
        
        mock_ticker_instance = MagicMock()
        mock_ticker_instance.history.return_value = mock_history
        mock_ticker.return_value = mock_ticker_instance
        
        response = client.get("/api/v1/stock/AAPL/history?period=1mo")
        
        assert response.status_code in [200, 404]

    def test_get_history_invalid_period(self, client):
        """Test GET with invalid period."""
        response = client.get("/api/v1/stock/AAPL/history?period=invalid")
        assert response.status_code == 400

    @patch("backend.services.market_service.yf.Ticker")
    def test_compare_stocks(self, mock_ticker, client):
        """Test GET /api/v1/stock/compare."""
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
        
        response = client.get("/api/v1/stock/compare?symbols=AAPL,GOOGL")
        
        assert response.status_code in [200, 400]

    def test_compare_stocks_missing_param(self, client):
        """Test compare without symbols param."""
        response = client.get("/api/v1/stock/compare")
        assert response.status_code == 400

    def test_compare_stocks_too_many(self, client):
        """Test compare with too many symbols."""
        symbols = ",".join([f"SYM{i}" for i in range(11)])
        response = client.get(f"/api/v1/stock/compare?symbols={symbols}")
        assert response.status_code == 400


class TestAnalyzeRoutes:
    """Test cases for Analyze API endpoints."""

    def test_health_endpoint(self, client):
        """Test GET /api/v1/analyze/health."""
        response = client.get("/api/v1/analyze/health")
        
        assert response.status_code == 200
        data = response.get_json()
        assert "status" in data
        assert "groq" in data or data.get("groq") is not None

    def test_analyze_missing_body(self, client):
        """Test POST without request body."""
        response = client.post("/api/v1/analyze")
        assert response.status_code == 400

    def test_analyze_missing_symbol(self, client):
        """Test POST without symbol."""
        response = client.post(
            "/api/v1/analyze",
            json={}
        )
        assert response.status_code == 400

    def test_analyze_invalid_symbol(self, client):
        """Test POST with invalid symbol."""
        response = client.post(
            "/api/v1/analyze",
            json={"symbol": "123"}
        )
        assert response.status_code == 400


class Test404:
    """Test cases for 404 errors."""

    def test_404_not_found(self, client):
        """Test 404 error handler."""
        response = client.get("/api/v1/nonexistent")
        assert response.status_code == 404
        data = response.get_json()
        assert data["success"] is False