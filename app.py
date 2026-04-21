"""MarketAI Flask Application.

Main entry point for the MarketAI application. This module initializes
the Flask app and loads environment variables first.
"""

from dotenv import load_dotenv

load_dotenv()

import os
from flask import Flask

from config import get_config
from backend.app import create_app


def main() -> Flask:
    """Create and configure the Flask application.

    Returns:
        Configured Flask application instance.
    """
    config_name: str = os.getenv("FLASK_ENV", "development")
    app: Flask = create_app(config_name)
    return app


if __name__ == "__main__":
    app: Flask = main()
    port: int = int(os.getenv("PORT", "5000"))
    debug: bool = os.getenv("FLASK_ENV", "development") == "development"
    app.run(host="0.0.0.0", port=port, debug=debug)