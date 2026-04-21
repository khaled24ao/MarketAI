"""Validators utility for MarketAI application.

This module provides validation functions for API request parameters.
"""

import re
from typing import Any


def validate_symbol(symbol: str) -> tuple[bool, str | None]:
    """Validate stock symbol format.

    Args:
        symbol: Stock symbol to validate.

    Returns:
        Tuple of (is_valid, error_message).
    """
    if not symbol:
        return False, "Symbol is required"

    if not isinstance(symbol, str):
        return False, "Symbol must be a string"

    symbol = symbol.strip().upper()

    if not re.match(r"^[A-Z]{1,5}$", symbol):
        return False, "Invalid symbol format. Must be 1-5 uppercase letters"

    return True, None


def validate_date(date_str: str) -> tuple[bool, str | None]:
    """Validate date string format (YYYY-MM-DD).

    Args:
        date_str: Date string to validate.

    Returns:
        Tuple of (is_valid, error_message).
    """
    if not date_str:
        return False, "Date is required"

    date_pattern: re.Pattern = re.compile(r"^\d{4}-\d{2}-\d{2}$")
    if not date_pattern.match(date_str):
        return False, "Invalid date format. Use YYYY-MM-DD"

    return True, None


def validate_positive_integer(value: Any, field_name: str) -> tuple[bool, str | None]:
    """Validate positive integer value.

    Args:
        value: Value to validate.
        field_name: Name of the field for error message.

    Returns:
        Tuple of (is_valid, error_message).
    """
    try:
        int_value: int = int(value)
        if int_value <= 0:
            return False, f"{field_name} must be positive"
        return True, None
    except (ValueError, TypeError):
        return False, f"{field_name} must be an integer"


def validate_range(value: Any, field_name: str, min_val: float, max_val: float) -> tuple[bool, str | None]:
    """Validate value is within specified range.

    Args:
        value: Value to validate.
        field_name: Name of the field for error message.
        min_val: Minimum allowed value.
        max_val: Maximum allowed value.

    Returns:
        Tuple of (is_valid, error_message).
    """
    try:
        float_value: float = float(value)
        if float_value < min_val or float_value > max_val:
            return False, f"{field_name} must be between {min_val} and {max_val}"
        return True, None
    except (ValueError, TypeError):
        return False, f"{field_name} must be a number"


def validate_required_fields(data: dict, required_fields: list[str]) -> tuple[bool, str | None]:
    """Validate that all required fields are present in data.

    Args:
        data: Dictionary containing data.
        required_fields: List of required field names.

    Returns:
        Tuple of (is_valid, error_message).
    """
    missing_fields: list[str] = [field for field in required_fields if field not in data]

    if missing_fields:
        return False, f"Missing required fields: {', '.join(missing_fields)}"

    return True, None