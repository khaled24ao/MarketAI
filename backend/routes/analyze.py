"""Analyze routes for MarketAI application.

This module provides API endpoints for AI-powered market analysis.
"""

from flask import Blueprint, current_app, request, jsonify

from backend.services.ai_service import get_ai_service
from backend.services.market_service import get_market_service
from backend.services.news_service import get_news_service
from backend.services.analysis_service import get_analysis_service
from backend.utils.responses import success_response, error_response
from backend.utils.validators import validate_symbol

analyze_bp = Blueprint("analyze", __name__)


@analyze_bp.route("", methods=["POST"])
def analyze() -> tuple[dict, int]:
    """Run full AI analysis on a stock symbol.

    Request JSON:
        symbol: Stock symbol to analyze.

    Returns:
        JSON response with complete analysis.
    """
    data: dict = request.get_json(silent=True)
    if not data:
        return error_response("Request body is required", 400)

    symbol: str = data.get("symbol", "")
    if not symbol:
        return error_response("symbol is required", 400)

    is_valid, error_msg = validate_symbol(symbol)
    if not is_valid:
        return error_response(error_msg, 400)

    analysis_service = get_analysis_service(
        current_app.config,
        get_ai_service(current_app.config),
        get_market_service(current_app.config),
        get_news_service(current_app.config),
    )

    result = analysis_service.analyze_stock(symbol.upper())

    if "error" in result:
        return error_response(result.get("error", "Analysis failed"), 404)

    return success_response(result)


@analyze_bp.route("/symbol/<symbol>", methods=["GET"])
def analyze_symbol(symbol: str) -> tuple[dict, int]:
    """Analyze a stock symbol with AI (alternative route).

    Args:
        symbol: Stock symbol to analyze.

    Returns:
        JSON response with analysis data.
    """
    is_valid, error_msg = validate_symbol(symbol)
    if not is_valid:
        return error_response(error_msg, 400)

    analysis_service = get_analysis_service(
        current_app.config,
        get_ai_service(current_app.config),
        get_market_service(current_app.config),
        get_news_service(current_app.config),
    )

    result = analysis_service.analyze_stock(symbol.upper())

    if "error" in result:
        return error_response(result.get("error", "Analysis failed"), 404)

    return success_response(result)


@analyze_bp.route("/compare", methods=["POST"])
def compare_symbols() -> tuple[dict, int]:
    """Compare multiple stock symbols.

    Request body:
        symbols: List of stock symbols.

    Returns:
        JSON response with comparison data.
    """
    data: dict = request.get_json(silent=True)
    if not data:
        return error_response("Request body is required", 400)

    symbols: list = data.get("symbols", [])
    if not symbols:
        return error_response("symbols list is required", 400)

    for symbol in symbols:
        is_valid, error_msg = validate_symbol(symbol)
        if not is_valid:
            return error_response(error_msg, 400)

    symbols = [s.upper() for s in symbols]

    try:
        analysis_service = get_analysis_service(
            current_app.config,
            get_ai_service(current_app.config),
            get_market_service(current_app.config),
            get_news_service(current_app.config),
        )

        result = analysis_service.analyze_stock(symbol.upper())
    except Exception as e:
        current_app.logger.error(f"Analysis error: {e}")
        return error_response(f"Analysis failed: {str(e)}", 500)

    if "error" in result:
        return error_response(result.get("error", "Analysis failed"), 404)

    return success_response(result)


@analyze_bp.route("/sentiment/<symbol>", methods=["GET"])
def get_sentiment(symbol: str) -> tuple[dict, int]:
    """Get market sentiment for a symbol.

    Args:
        symbol: Stock symbol.

    Returns:
        JSON response with sentiment data.
    """
    is_valid, error_msg = validate_symbol(symbol)
    if not is_valid:
        return error_response(error_msg, 400)

    analysis_service = get_analysis_service(
        current_app.config,
        get_ai_service(current_app.config),
        get_market_service(current_app.config),
        get_news_service(current_app.config),
    )

    result = analysis_service.get_market_sentiment(symbol.upper())

    if "error" in result:
        return error_response(result.get("error", "Sentiment analysis failed"), 400)

    return success_response(result)


@analyze_bp.route("/chat", methods=["POST"])
def chat() -> tuple[dict, int]:
    """Chat with AI model.

    Request body:
        message: User message.
        context: Additional context (optional).

    Returns:
        JSON response with AI response.
    """
    data: dict = request.get_json(silent=True)
    if not data:
        return error_response("Request body is required", 400)

    message: str = data.get("message", "")
    if not message:
        return error_response("message is required", 400)

    context: str = data.get("context", "")

    ai_service = get_ai_service(current_app.config)

    if not ai_service.is_available:
        return error_response("AI service not available", 503)

    result = ai_service.chat(message, context)

    if "error" in result:
        return error_response(result.get("error", "Chat failed"), 400)

    return success_response(result)


@analyze_bp.route("/health", methods=["GET"])
def health() -> tuple[dict, int]:
    """Check health status of services.

    Returns:
        JSON response with health status.
    """
    ai_service = get_ai_service(current_app.config)
    market_service = get_market_service(current_app.config)
    news_service = get_news_service(current_app.config)

    health_status = {
        "status": "ok",
        "groq": ai_service.is_available,
        "market": market_service.is_available,
        "news": news_service.is_available,
    }

    return jsonify(health_status), 200


@analyze_bp.route("/metrics", methods=["GET"])
def metrics() -> str:
    """Prometheus metrics endpoint.

    Returns:
        Prometheus formatted metrics.
    """
    from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
    
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}