"""
Configuration module for DevOps Intelligence System.
Manages all application settings and environment variables.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Settings:
    """Application configuration settings."""

    # API Configuration
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    AGENT_MODEL: str = "gemini-2.5-flash-lite"

    # Server Configuration
    API_HOST: str = os.getenv("API_HOST", "localhost")
    API_PORT: int = int(os.getenv("API_PORT", "8086"))

    # Database Configuration
    DB_FILE: str = os.getenv("DB_FILE", "devops_intelligence.db")

    # Application Metadata
    APP_NAME: str = os.getenv("APP_NAME", "DevOps Intelligence System")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # DevOps Configuration
    DEFAULT_CLOUD_PROVIDER: str = os.getenv("DEFAULT_CLOUD_PROVIDER", "AWS")
    DEFAULT_REGION: str = os.getenv("DEFAULT_REGION", "us-east-1")
    MONITORING_INTERVAL: int = int(os.getenv("MONITORING_INTERVAL", "300"))

    # Alert Thresholds
    ALERT_THRESHOLD_CPU: int = int(os.getenv("ALERT_THRESHOLD_CPU", "80"))
    ALERT_THRESHOLD_MEMORY: int = int(os.getenv("ALERT_THRESHOLD_MEMORY", "85"))
    ALERT_THRESHOLD_DISK: int = int(os.getenv("ALERT_THRESHOLD_DISK", "90"))

    # Performance Targets (DORA Metrics)
    TARGET_DEPLOYMENT_FREQUENCY: str = os.getenv("TARGET_DEPLOYMENT_FREQUENCY", "daily")
    TARGET_MTTR_HOURS: float = float(os.getenv("TARGET_MTTR_HOURS", "1"))
    TARGET_CHANGE_FAILURE_RATE: float = float(os.getenv("TARGET_CHANGE_FAILURE_RATE", "0.15"))
    TARGET_LEAD_TIME_HOURS: float = float(os.getenv("TARGET_LEAD_TIME_HOURS", "24"))

    @classmethod
    def validate(cls):
        """Validate critical configuration settings."""
        if not cls.GEMINI_API_KEY:
            raise ValueError(
                "GEMINI_API_KEY is required. Please set it in .env file."
            )

        return True


# Initialize settings
settings = Settings()
