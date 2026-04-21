"""Unit tests for Validators."""

import pytest

from backend.utils.validators import (
    validate_symbol,
    validate_date,
    validate_positive_integer,
    validate_range,
    validate_required_fields,
)


class TestValidateSymbol:
    """Test cases for validate_symbol."""

    def test_valid_symbol(self):
        """Test valid stock symbols."""
        is_valid, error = validate_symbol("AAPL")
        assert is_valid is True
        assert error is None

    def test_valid_symbol_lowercase(self):
        """Test lowercase symbol gets uppercased."""
        is_valid, error = validate_symbol("aapl")
        assert is_valid is True

    def test_empty_symbol(self):
        """Test empty symbol."""
        is_valid, error = validate_symbol("")
        assert is_valid is False
        assert error is not None

    def test_invalid_symbol_numbers(self):
        """Test symbol with numbers."""
        is_valid, error = validate_symbol("AAPL123")
        assert is_valid is False

    def test_invalid_symbol_special_chars(self):
        """Test symbol with special characters."""
        is_valid, error = validate_symbol("AAPL!")
        assert is_valid is False

    def test_too_long_symbol(self):
        """Test symbol longer than 5 chars."""
        is_valid, error = validate_symbol("VERYLONGSYMBOL")
        assert is_valid is False


class TestValidateDate:
    """Test cases for validate_date."""

    def test_valid_date(self):
        """Test valid date format."""
        is_valid, error = validate_date("2024-01-15")
        assert is_valid is True
        assert error is None

    def test_empty_date(self):
        """Test empty date."""
        is_valid, error = validate_date("")
        assert is_valid is False

    def test_invalid_date_format(self):
        """Test invalid date format."""
        is_valid, error = validate_date("01-15-2024")
        assert is_valid is False


class TestValidatePositiveInteger:
    """Test cases for validate_positive_integer."""

    def test_valid_positive_int(self):
        """Test valid positive integer."""
        is_valid, error = validate_positive_integer(10, "count")
        assert is_valid is True
        assert error is None

    def test_zero_value(self):
        """Test zero value (invalid)."""
        is_valid, error = validate_positive_integer(0, "count")
        assert is_valid is False

    def test_negative_value(self):
        """Test negative value."""
        is_valid, error = validate_positive_integer(-5, "count")
        assert is_valid is False

    def test_string_value(self):
        """Test string value."""
        is_valid, error = validate_positive_integer("ten", "count")
        assert is_valid is False


class TestValidateRange:
    """Test cases for validate_range."""

    def test_valid_in_range(self):
        """Test value within range."""
        is_valid, error = validate_range(5.0, "value", 0.0, 10.0)
        assert is_valid is True
        assert error is None

    def test_value_below_range(self):
        """Test value below range."""
        is_valid, error = validate_range(-1.0, "value", 0.0, 10.0)
        assert is_valid is False

    def test_value_above_range(self):
        """Test value above range."""
        is_valid, error = validate_range(11.0, "value", 0.0, 10.0)
        assert is_valid is False


class TestValidateRequiredFields:
    """Test cases for validate_required_fields."""

    def test_all_fields_present(self):
        """Test all required fields present."""
        data = {"name": "John", "email": "john@example.com"}
        is_valid, error = validate_required_fields(data, ["name", "email"])
        assert is_valid is True
        assert error is None

    def test_missing_fields(self):
        """Test missing required fields."""
        data = {"name": "John"}
        is_valid, error = validate_required_fields(data, ["name", "email"])
        assert is_valid is False
        assert "email" in error

    def test_empty_fields_list(self):
        """Test empty required fields list."""
        data = {"name": "John"}
        is_valid, error = validate_required_fields(data, [])
        assert is_valid is True