"""Analysis Service for MarketAI application.

This module provides AI-powered analysis of market data with comprehensive insights.
"""

import json
import logging
import re
from typing import Any

from config import Config

from backend.services.ai_service import AIService
from backend.services.market_service import MarketService
from backend.services.news_service import NewsService


class AnalysisService:
    """Service for AI-powered market analysis."""

    SYSTEM_PROMPT = """You are an expert financial analyst.
Analyze this stock and return JSON only (no other text):"""

    def __init__(
        self,
        config: Config,
        ai_service: AIService,
        market_service: MarketService,
        news_service: NewsService,
    ) -> None:
        """Initialize the analysis service.

        Args:
            config: Configuration object.
            ai_service: AI service instance.
            market_service: Market service instance.
            news_service: News service instance.
        """
        self._config = config
        self._ai_service = ai_service
        self._market_service = market_service
        self._news_service = news_service
        self._logger = logging.getLogger(__name__)

    @property
    def is_available(self) -> bool:
        """Check if analysis service is available.

        Returns:
            True if service is available, False otherwise.
        """
        return self._ai_service.is_available

    def analyze_stock(self, symbol: str) -> dict[str, Any]:
        """Perform comprehensive analysis of a stock symbol.

        Args:
            symbol: Stock symbol to analyze.

        Returns:
            Dictionary containing the complete analysis.
        """
        self._logger.info(f"Starting comprehensive analysis for {symbol}")

        # Get stock data
        stock_data = self._market_service.get_stock_data(symbol)
        
        # Always include stock_data if available
        if stock_data and "error" in stock_data:
            self._logger.warning(f"Error fetching stock data: {stock_data.get('error')}")
            # Continue with empty stock_data but still try other services
        
        # Get news if available
        news = []
        company_name = (stock_data.get("company_name") if stock_data else None) or symbol
        try:
            news_result = self._news_service.get_stock_news(symbol, company_name)
            if isinstance(news_result, list) and news_result and "error" not in str(news_result[0]):
                news = news_result
                self._logger.info(f"Fetched {len(news)} news items")
            else:
                self._logger.warning("No news available")
        except Exception as e:
            self._logger.warning(f"News fetch error: {e}")

        # Get price history if available
        price_history = []
        try:
            price_history_result = self._market_service.get_price_history(symbol, "1mo")
            if isinstance(price_history_result, list) and len(price_history_result) > 0:
                if "error" not in (price_history_result[0] if price_history_result else {}):
                    price_history = price_history_result
                    self._logger.info(f"Fetched {len(price_history)} price data points")
        except Exception as e:
            self._logger.warning(f"Price history error: {e}")

        if not self._ai_service.is_available:
            self._logger.warning("AI service not available, returning basic data")
            return {
                "symbol": symbol,
                "stock_data": stock_data,
                "news": news,
                "price_history": price_history,
                "ai_analysis": {"error": "AI service not available"},
            }

        self._logger.info(f"Sending data to AI for analysis")
        
        # Always call AI even if no data
        try:
            analysis = self._ai_service.analyze_stock_complete(
                stock_data=stock_data,
                news=news or [],
                price_history=price_history or [],
            )
        except Exception as e:
            self._logger.error(f"AI analysis error: {e}")
            analysis = f'{{"error": "{str(e)}"}}'

        parsed_analysis = self._parse_analysis(analysis)

        self._logger.info(f"Completed analysis for {symbol}")
        return {
            "symbol": symbol,
            "stock_data": stock_data,
            "news": news,
            "price_history": price_history,
            "ai_analysis": parsed_analysis,
        }

    def _parse_analysis(self, raw_analysis: str) -> dict[str, Any]:
        """Parse raw AI analysis text to JSON.

        Args:
            raw_analysis: Raw analysis string from AI.

        Returns:
            Parsed analysis dictionary.
        """
        # Check for error in raw response
        if not raw_analysis or "error" in raw_analysis.lower():
            return {
                "summary": "AI analysis currently unavailable. Please try again later.",
                "sentiment": "neutral",
                "recommendation": "hold",
                "confidence": 0,
                "error": raw_analysis if raw_analysis else "Empty response",
            }
        
        try:
            json_match = re.search(r'\{[\s\S]*\}', raw_analysis)
            if json_match:
                parsed = json.loads(json_match.group())
                if parsed:
                    return parsed
        except (json.JSONDecodeError, Exception) as e:
            self._logger.warning(f"Failed to parse AI response: {str(e)}")

        # Return raw text as summary if parsing fails
        return {
            "summary": raw_analysis[:500] if len(raw_analysis) > 500 else raw_analysis,
            "sentiment": "neutral",
            "recommendation": "hold",
            "confidence": 5,
        }

    def analyze_symbol(self, symbol: str) -> dict[str, Any]:
        """Analyze a stock symbol using AI (legacy method).

        Args:
            symbol: Stock symbol to analyze.

        Returns:
            Dictionary containing the analysis.
        """
        return self.analyze_stock(symbol)

    def compare_symbols(self, symbols: list[str]) -> dict[str, Any]:
        """Compare multiple stock symbols.

        Args:
            symbols: List of stock symbols to compare.

        Returns:
            Dictionary containing comparison data.
        """
        self._logger.info(f"Comparing {len(symbols)} symbols")

        quotes: list[dict] = []
        news_items: list[dict] = []

        for symbol in symbols:
            quote: dict = self._market_service.get_quote(symbol)
            if "error" not in quote:
                quotes.append(quote)

            news: dict = self._news_service.search_symbol_news(symbol)
            if "results" in news:
                news_items.extend(news["results"][:2])

        if self._ai_service.is_available:
            summary: dict = self._ai_service.analyze_news(news_items)
            ai_summary: str | None = summary.get("summary")
        else:
            ai_summary = None

        return {
            "symbols": symbols,
            "quotes": quotes,
            "ai_summary": ai_summary,
        }

    def get_market_sentiment(self, symbol: str) -> dict[str, Any]:
        """Get market sentiment for a symbol.

        Args:
            symbol: Stock symbol.

        Returns:
            Dictionary containing sentiment analysis.
        """
        news: dict = self._news_service.search_symbol_news(symbol)

        if "error" in news or not news.get("results"):
            return {"error": "No news available for sentiment analysis"}

        if self._ai_service.is_available:
            analysis: dict = self._ai_service.analyze_news(news["results"])
            sentiment: str | None = analysis.get("summary")
        else:
            sentiment = None

        return {
            "symbol": symbol,
            "sentiment": sentiment,
            "news_count": len(news.get("results", [])),
        }


def get_analysis_service(
    config: Config,
    ai_service: AIService,
    market_service: MarketService,
    news_service: NewsService,
) -> AnalysisService:
    """Get analysis service instance.

    Args:
        config: Configuration object.
        ai_service: AI service instance.
        market_service: Market service instance.
        news_service: News service instance.

    Returns:
        AnalysisService instance.
    """
    return AnalysisService(config, ai_service, market_service, news_service)