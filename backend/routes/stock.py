"""Stock routes for MarketAI application.

This module provides API endpoints for stock market data.
"""

from flask import Blueprint, current_app, request

from backend.services.market_service import get_market_service
from backend.utils.responses import success_response, error_response
from backend.utils.validators import validate_symbol

stock_bp = Blueprint("stock", __name__)


@stock_bp.route("/<symbol>", methods=["GET"])
def get_stock(symbol: str) -> tuple[dict, int]:
    """Get real-time stock data for a symbol.

    Args:
        symbol: Stock symbol.

    Returns:
        JSON response with stock data.
    """
    is_valid, error_msg = validate_symbol(symbol)
    if not is_valid:
        return error_response(error_msg, 400)

    market_service = get_market_service(current_app.config)
    stock_data = market_service.get_stock_data(symbol.upper())

    if "error" in stock_data:
        return error_response(stock_data.get("error", "Stock not found"), 404)

    return success_response(stock_data)


@stock_bp.route("/<symbol>/history", methods=["GET"])
def get_history(symbol: str) -> tuple[dict, int]:
    """Get price history for a symbol.

    Args:
        symbol: Stock symbol.
        period: Time period query param (1d, 5d, 1mo, 3mo, 6mo, 1y).

    Returns:
        JSON response with historical data.
    """
    is_valid, error_msg = validate_symbol(symbol)
    if not is_valid:
        return error_response(error_msg, 400)

    period: str = request.args.get("period", "1mo")
    valid_periods = ["1d", "5d", "1mo", "3mo", "6mo", "1y"]
    if period not in valid_periods:
        return error_response(f"Invalid period. Must be one of: {valid_periods}", 400)

    market_service = get_market_service(current_app.config)
    history = market_service.get_price_history(symbol.upper(), period)

    if history and "error" in history[0]:
        return error_response(history[0].get("error", "Failed to get historical data"), 404)

    if not history:
        return error_response("No historical data available", 404)

    return success_response({"symbol": symbol.upper(), "period": period, "data": history})


@stock_bp.route("/compare", methods=["GET"])
def compare_stocks() -> tuple[dict, int]:
    """Compare multiple stocks.

    Args:
        symbols: Comma-separated stock symbols query param.

    Returns:
        JSON response with stock summaries.
    """
    symbols_param: str = request.args.get("symbols", "")
    if not symbols_param:
        return error_response("symbols query param is required", 400)

    symbols = [s.strip().upper() for s in symbols_param.split(",")]

    if len(symbols) > 10:
        return error_response("Maximum 10 symbols allowed", 400)

    for symbol in symbols:
        is_valid, error_msg = validate_symbol(symbol)
        if not is_valid:
            return error_response(f"Invalid symbol '{symbol}': {error_msg}", 400)

    market_service = get_market_service(current_app.config)
    results = market_service.get_multiple_stocks(symbols)

    return success_response({"symbols": symbols, "data": results})


@stock_bp.route("/search", methods=["GET"])
def search_symbols() -> tuple[dict, int]:
    """Search for stock symbols.

    Args:
        q: Search query query param.

    Returns:
        JSON response with search results.
    """
    query: str = request.args.get("q", "")
    if not query:
        return error_response("q query param is required", 400)

    market_service = get_market_service(current_app.config)
    results = market_service.search_symbols(query)

    if "error" in results:
        return error_response(results.get("error", "Search failed"), 400)

    return success_response(results)