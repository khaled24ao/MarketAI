"""Response utility for MarketAI application.

This module provides standardized response formatting for API endpoints.
"""

from flask import jsonify
from typing import Any


def success_response(data: Any, message: str = "Success", status_code: int = 200) -> tuple[dict, int]:
    """Create a success response.

    Args:
        data: Data to include in response.
        message: Success message.
        status_code: HTTP status code.

    Returns:
        Tuple of response dictionary and status code.
    """
    response: dict = {
        "success": True,
        "message": message,
        "data": data,
    }
    return jsonify(response), status_code


def error_response(message: str, status_code: int, details: Any = None) -> tuple[dict, int]:
    """Create an error response.

    Args:
        message: Error message.
        status_code: HTTP status code.
        details: Additional error details.

    Returns:
        Tuple of response dictionary and status code.
    """
    response: dict = {
        "success": False,
        "message": message,
    }
    if details:
        response["details"] = details

    return jsonify(response), status_code


def paginated_response(
    items: list[Any],
    page: int,
    per_page: int,
    total: int,
    status_code: int = 200,
) -> tuple[dict, int]:
    """Create a paginated response.

    Args:
        items: List of items for current page.
        page: Current page number.
        per_page: Items per page.
        total: Total number of items.
        status_code: HTTP status code.

    Returns:
        Tuple of response dictionary and status code.
    """
    response: dict = {
        "success": True,
        "data": items,
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": total,
            "pages": (total + per_page - 1) // per_page,
        },
    }
    return jsonify(response), status_code