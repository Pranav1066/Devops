"""
Logging utility for DevOps Intelligence System.
Provides structured logging with JSON format for production.
"""

import logging
import sys
from pathlib import Path
from pythonjsonlogger import jsonlogger
from config import settings


def setup_logger(
    name: str,
    log_level: str = None,
    log_file: str = None,
    json_format: bool = False
) -> logging.Logger:
    """
    Set up a logger with console and optional file handlers.

    Args:
        name: Logger name
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional file path for logging
        json_format: Use JSON formatting for structured logs

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)

    # Set log level
    level = getattr(logging, (log_level or settings.LOG_LEVEL).upper())
    logger.setLevel(level)

    # Remove existing handlers
    logger.handlers.clear()

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)

    if json_format and not settings.DEBUG:
        # JSON formatter for production
        formatter = jsonlogger.JsonFormatter(
            "%(asctime)s %(name)s %(levelname)s %(message)s"
        )
    else:
        # Simple formatter for development
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler (optional)
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def get_logger(name: str) -> logging.Logger:
    """
    Get or create a logger with standard configuration.

    Args:
        name: Logger name

    Returns:
        Logger instance
    """
    return setup_logger(name)


# Application logger
app_logger = setup_logger(
    "devops_intelligence",
    log_file="logs/devops_intelligence.log",
    json_format=True
)
