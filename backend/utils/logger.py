"""Logger utility for MarketAI application.

This module provides structured logging functionality for the application.
"""

import logging
import sys
from typing import Any


def setup_logger(app: Any, config: Any) -> None:
    """Setup application logger with configured settings.

    Args:
        app: Flask application instance.
        config: Configuration object.
    """
    logger: logging.Logger = app.logger
    logger.setLevel(getattr(logging, config.LOG_LEVEL.upper()))

    handler: logging.StreamHandler = logging.StreamHandler(sys.stdout)
    handler.setLevel(getattr(logging, config.LOG_LEVEL.upper()))

    formatter: logging.Formatter = logging.Formatter(config.LOG_FORMAT)
    handler.setFormatter(formatter)

    logger.handlers.clear()
    logger.addHandler(handler)

    logger.info(f"Logger configured with level: {config.LOG_LEVEL}")