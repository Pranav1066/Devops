"""
Configuration settings for the Wealth Intelligence System.
Loads settings from environment variables with defaults.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings:
    """Application configuration settings."""

    # API Configuration
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    AGENT_MODEL = "gemini-2.0-flash"

    # Server Configuration
    API_HOST = os.getenv("API_HOST", "localhost")
    API_PORT = int(os.getenv("API_PORT", 8085))

    # Database Configuration
    DB_FILE = os.getenv("DATABASE", "wealth.db")

    # Application Configuration
    APP_NAME = "Wealth Intelligence System"
    APP_VERSION = "1.0.0"
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    # Wealth-specific Configuration
    DEFAULT_CURRENCY = os.getenv("DEFAULT_CURRENCY", "USD")
    RISK_FREE_RATE = float(os.getenv("RISK_FREE_RATE", "0.04"))  # 4% default
    MARKET_RETURN = float(os.getenv("MARKET_RETURN", "0.10"))  # 10% default

    @classmethod
    def validate(cls):
        """Validate critical configuration settings."""
        if not cls.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is not set in environment variables")
        return True


# Create a singleton instance
settings = Settings()
