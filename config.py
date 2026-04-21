"""Configuration settings for MarketAI application.

This module contains all configuration settings including environment
variables, API keys, and application-specific settings.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(override=True)

BASE_DIR: Path = Path(__file__).parent


class Config:
    """Base configuration class."""

    # Flask
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    DEBUG: bool = False
    TESTING: bool = False
    FLASK_ENV: str = os.getenv("FLASK_ENV", "development")
    PORT: int = int(os.getenv("PORT", "5000"))

    # API Versions
    API_PREFIX: str = "/api/v1"

    # Groq
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
    GROQ_MAX_TOKENS: int = int(os.getenv("GROQ_MAX_TOKENS", "2048"))
    GROQ_TEMPERATURE: float = float(os.getenv("GROQ_TEMPERATURE", "0.7"))

    # Services
    YFINANCE_ENABLED: bool = os.getenv("YFINANCE_ENABLED", "true").lower() == "true"
    DDG_SEARCH_ENABLED: bool = os.getenv("DDG_SEARCH_ENABLED", "true").lower() == "true"
    DDG_MAX_RESULTS: int = int(os.getenv("DDG_MAX_RESULTS", "10"))

    # Redis
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_DB: int = int(os.getenv("REDIS_DB", "0"))
    REDIS_ENABLED: bool = os.getenv("REDIS_ENABLED", "false").lower() == "true"

    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = os.getenv("RATE_LIMIT_ENABLED", "true").lower() == "true"
    RATE_LIMIT_DEFAULT: str = "100 per minute"
    RATE_LIMIT_STORAGE: str = "memory"

    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_FILE: str = os.getenv("LOG_FILE", "")

    # SENTRY
    SENTRY_DSN: str = os.getenv("SENTRY_DSN", "")

    # Security
    MAX_CONTENT_LENGTH: int = 16 * 1024 * 1024
    CORS_ORIGINS: list[str] = [
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "*").split(",")
        if origin.strip()
    ]
    CORS_MAX_AGE: int = 3600

    # Swagger
    SWAGGER_ENABLED: bool = os.getenv("SWAGGER_ENABLED", "true").lower() == "true"
    SWAGGER_TITLE: str = "MarketAI API"
    SWAGGER_VERSION: str = "1.0.0"

    # Metrics
    METRICS_ENABLED: bool = os.getenv("METRICS_ENABLED", "true").lower() == "true"

    # Database (future)
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")

    # Cache TTL
    CACHE_TTL_STOCK: int = 300
    CACHE_TTL_NEWS: int = 300
    CACHE_TTL_HISTORY: int = 300


class DevelopmentConfig(Config):
    """Development configuration."""

    DEBUG: bool = True
    LOG_LEVEL: str = "DEBUG"
    SWAGGER_ENABLED: bool = True
    REDIS_ENABLED: bool = False


class ProductionConfig(Config):
    """Production configuration."""

    DEBUG: bool = False
    LOG_LEVEL: str = "WARNING"
    SWAGGER_ENABLED: bool = False
    TESTING: bool = False
    CORS_MAX_AGE: int = 600

    @classmethod
    def init_app(cls) -> None:
        """Initialize production-specific configurations."""
        if cls.SECRET_KEY == "dev-secret-key-change-in-production":
            raise ValueError("SECRET_KEY must be set in production")
        
        if not cls.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY must be set in production")


class TestingConfig(Config):
    """Testing configuration."""

    TESTING: bool = True
    DEBUG: bool = True
    LOG_LEVEL: str = "DEBUG"
    REDIS_ENABLED: bool = False


config_by_name: dict[str, type[Config]] = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig,
}


def get_config(config_name: str | None = None) -> type[Config]:
    """Get configuration class by name.

    Args:
        config_name: Name of the configuration environment.
            Defaults to os.getenv("FLASK_ENV") or "development".

    Returns:
        Configuration class.

    Raises:
        ValueError: If config_name is not recognized.
    """
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    if config_name not in config_by_name:
        raise ValueError(f"Unknown config name: {config_name}")

    return config_by_name[config_name]