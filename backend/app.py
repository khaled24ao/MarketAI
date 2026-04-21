"""Backend Flask Application Factory.

This module implements the Factory pattern for creating a configured
Flask application with all necessary extensions and blueprints.
"""

from flask import Flask, render_template
from flask_cors import CORS

from config import get_config
from backend.utils.logger import setup_logger


def create_app(config_name: str = "development") -> Flask:
    """Create and configure the Flask application using Factory pattern.

    Args:
        config_name: Name of the configuration environment.
            Defaults to "development".

    Returns:
        Configured Flask application instance.
    """
    config_class: type = get_config(config_name)
    config: config_class = config_class()

    app: Flask = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
    )

    @app.route("/")
    def index() -> str:
        """Serve the main dashboard."""
        return render_template("index.html")

    app.config.from_object(config)

    setup_logger(app, config)

    CORS(app, resources={r"/api/*": {"origins": config.CORS_ORIGINS}})

    _register_blueprints(app)
    _register_error_handlers(app)

    return app


def _register_blueprints(app: Flask) -> None:
    """Register blueprints with the Flask application.

    Args:
        app: Flask application instance.
    """
    from backend.routes.stock import stock_bp
    from backend.routes.analyze import analyze_bp

    app.register_blueprint(stock_bp, url_prefix="/api/v1/stock")
    app.register_blueprint(analyze_bp, url_prefix="/api/v1/analyze")


def _register_error_handlers(app: Flask) -> None:
    """Register error handlers with the Flask application.

    Args:
        app: Flask application instance.
    """
    from flask import jsonify

    from backend.utils.responses import error_response

    @app.errorhandler(400)
    def bad_request(error: Exception) -> tuple[dict, int]:
        """Handle 400 Bad Request errors."""
        app.logger.warning(f"Bad request: {error}")
        return error_response("Bad request", 400)

    @app.errorhandler(404)
    def not_found(error: Exception) -> tuple[dict, int]:
        """Handle 404 Not Found errors."""
        app.logger.warning(f"Not found: {error}")
        return error_response("Resource not found", 404)

    @app.errorhandler(500)
    def internal_error(error: Exception) -> tuple[dict, int]:
        """Handle 500 Internal Server errors."""
        app.logger.error(f"Internal server error: {error}")
        return error_response("Internal server error", 500)

    @app.errorhandler(Exception)
    def handle_exception(error: Exception) -> tuple[dict, int]:
        """Handle unhandled exceptions."""
        app.logger.critical(f"Unhandled exception: {error}")
        return error_response("Internal server error", 500)