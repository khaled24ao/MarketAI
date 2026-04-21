"""AI Service for MarketAI application.

This module provides AI-powered analysis using Groq API with llama-3.1-8b-instant model.
"""

import os
from typing import Any

from groq import Groq

from config import Config


class AIService:
    """Service for AI-powered analysis using Groq API."""

    SYSTEM_PROMPT = "You are an expert financial analyst. Analyze stocks and return valid JSON only."

    def __init__(self, config: Config) -> None:
        """Initialize the AI service.

        Args:
            config: Configuration object containing API settings.
        """
        self._config = config
        self._client: Groq | None = None

        # Get API key 
        api_key = getattr(config, 'GROQ_API_KEY', None) or os.environ.get('GROQ_API_KEY', '')
        
        if api_key:
            try:
                self._client = Groq(api_key=api_key)
            except Exception as e:
                import logging
                logging.getLogger(__name__).error(f"Failed to create Groq client: {e}")
        
        # AI settings
        self._model = getattr(config, 'GROQ_MODEL', 'llama-3.1-8b-instant')
        self._max_tokens = getattr(config, 'GROQ_MAX_TOKENS', 1024)
        self._temperature = getattr(config, 'GROQ_TEMPERATURE', 0.7)

    @property
    def is_available(self) -> bool:
        """Check if AI service is available.

        Returns:
            True if service is available, False otherwise.
        """
        import logging
        logger = logging.getLogger(__name__)
        
        if self._client is None:
            api_key = getattr(self._config, 'GROQ_API_KEY', None)
            logger.warning(f"AI service unavailable - no Groq client. API key: {bool(api_key)}")
            return False
        return self._client is not None

    def analyze_market(self, symbol: str, data: dict[str, Any]) -> dict[str, Any]:
        """Analyze market data for a given symbol.

        Args:
            symbol: Stock symbol to analyze.
            data: Market data to analyze.

        Returns:
            Dictionary containing the AI analysis.
        """
        if not self.is_available:
            return {
                "error": "AI service not available",
                "symbol": symbol,
            }

        prompt: str = self._build_market_prompt(symbol, data)

        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a financial analyst expert. Provide clear, concise analysis of stock market data.",
                    },
                    {"role": "user", "content": prompt},
                ],
                max_tokens=self._max_tokens,
                temperature=self._temperature,
            )

            return {
                "symbol": symbol,
                "analysis": response.choices[0].message.content,
                "model": self._model,
            }

        except Exception as e:
            return {"error": str(e), "symbol": symbol}

    def analyze_stock_complete(
        self,
        stock_data: dict[str, Any],
        news: list[dict[str, Any]],
        price_history: list[dict[str, Any]],
    ) -> str:
        """Perform complete stock analysis combining all data sources.

        Args:
            stock_data: Stock market data.
            news: News articles.
            price_history: Historical price data.

        Returns:
            Raw analysis string from AI.
        """
        if not self.is_available:
            return '{"error": "AI service not available"}'

        prompt = self._build_complete_analysis_prompt(stock_data, news, price_history)

        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {
                        "role": "system",
                        "content": self.SYSTEM_PROMPT,
                    },
                    {"role": "user", "content": prompt},
                ],
                max_tokens=2048,
                temperature=self._temperature,
            )

            return response.choices[0].message.content

        except Exception as e:
            return f'{{"error": "{str(e)}"}}'

    def analyze_news(self, news_items: list[dict[str, Any]]) -> dict[str, Any]:
        """Analyze news items using AI.

        Args:
            news_items: List of news items to analyze.

        Returns:
            Dictionary containing the AI analysis.
        """
        if not self.is_available:
            return {"error": "AI service not available"}

        prompt: str = self._build_news_prompt(news_items)

        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a financial news analyst. Summarize and analyze the key points from the provided news.",
                    },
                    {"role": "user", "content": prompt},
                ],
                max_tokens=self._max_tokens,
                temperature=self._temperature,
            )

            return {
                "summary": response.choices[0].message.content,
                "model": self._model,
            }

        except Exception as e:
            return {"error": str(e)}

    def chat(self, message: str, context: str = "") -> dict[str, Any]:
        """ Chat with AI model.

        Args:
            message: User message.
            context: Additional context for the conversation.

        Returns:
            Dictionary containing the AI response.
        """
        if not self.is_available:
            return {"error": "AI service not available"}

        messages: list[dict[str, str]] = [
            {
                "role": "system",
                "content": "You are a helpful financial assistant. Provide accurate and concise information.",
            }
        ]

        if context:
            messages.append({"role": "system", "content": context})

        messages.append({"role": "user", "content": message})

        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=messages,
                max_tokens=self._max_tokens,
                temperature=self._temperature,
            )

            return {
                "response": response.choices[0].message.content,
                "model": self._model,
            }

        except Exception as e:
            return {"error": str(e)}

    def _build_market_prompt(self, symbol: str, data: dict[str, Any]) -> str:
        """Build prompt for market analysis.

        Args:
            symbol: Stock symbol.
            data: Market data.

        Returns:
            Formatted prompt string.
        """
        prompt: str = f"Analyze the following stock data for {symbol}:\n\n"

        if "price" in data:
            prompt += f"Current Price: ${data['price']}\n"

        if "change" in data:
            prompt += f"Change: {data['change']}\n"

        if "volume" in data:
            prompt += f"Volume: {data['volume']}\n"

        if "high" in data and "low" in data:
            prompt += f"Range: ${data['low']} - ${data['high']}\n"

        if "news" in data and data["news"]:
            prompt += "\nRecent News:\n"
            for news_item in data["news"][:3]:
                prompt += f"- {news_item.get('title', 'N/A')}\n"

        prompt += "\nProvide a concise analysis with key insights."
        return prompt

    def _build_news_prompt(self, news_items: list[dict[str, Any]]) -> str:
        """Build prompt for news analysis.

        Args:
            news_items: List of news items.

        Returns:
            Formatted prompt string.
        """
        if not news_items:
            return "No news items to analyze."

        prompt: str = "Analyze the following news items:\n\n"

        for i, item in enumerate(news_items[:10], 1):
            title: str = item.get("title", "N/A")
            prompt += f"{i}. {title}\n"

        prompt += "\nProvide a summary and identify key trends."
        return prompt

    def _build_complete_analysis_prompt(
        self,
        stock_data: dict[str, Any],
        news: list[dict[str, Any]],
        price_history: list[dict[str, Any]],
    ) -> str:
        """Build prompt for complete stock analysis.

        Args:
            stock_data: Stock market data.
            news: News articles.
            price_history: Historical price data.

        Returns:
            Formatted prompt string.
        """
        symbol = stock_data.get("symbol", "N/A")
        prompt = f"""Analyze this stock and return JSON only (no other text):
{{
  summary: str,
  sentiment: bullish/bearish/neutral,
  recommendation: buy/hold/sell,
  confidence: 1-10,
  price_target: estimated target price,
  key_factors: [5 factors affecting the stock],
  risks: [3 main risks],
  opportunities: [3 opportunities],
  technical_analysis: {{
    trend: upward/downward/sideways,
    support_level: float,
    resistance_level: float,
    momentum: strong/weak/neutral
  }},
  news_sentiment: positive/negative/neutral,
  short_term_outlook: str,
  long_term_outlook: str
}}

Stock Data:
- Symbol: {symbol}
- Company: {stock_data.get('company_name', 'N/A')}
- Sector: {stock_data.get('sector', 'N/A')}
- Current Price: ${stock_data.get('current_price', 'N/A')}
- Change: {stock_data.get('change', 'N/A')} ({stock_data.get('change_percent', 'N/A')})
- 52W High: ${stock_data.get('fifty_two_week_high', 'N/A')}
- 52W Low: ${stock_data.get('fifty_two_week_low', 'N/A')}
- PE Ratio: {stock_data.get('pe_ratio', 'N/A')}
- EPS: ${stock_data.get('eps', 'N/A')}
- Market Cap: {stock_data.get('market_cap', 'N/A')}
- Volume: {stock_data.get('volume', 'N/A')}

Recent News:
"""
        for i, item in enumerate(news[:5], 1):
            prompt += f"- {item.get('title', 'N/A')}\n"

        recent_history = price_history[-30:] if len(price_history) > 30 else price_history
        if recent_history:
            prices = [h.get("close") for h in recent_history if h.get("close")]
            if prices:
                prompt += f"\nPrice History (last 30 days): ${min(prices):.2f} - ${max(prices):.2f}"

        prompt += "\nReturn JSON only with your analysis."
        return prompt


def get_ai_service(config: Config) -> AIService:
    """Get AI service instance.

    Args:
        config: Configuration object.

    Returns:
        AIService instance.
    """
    return AIService(config)