"""
Logging utilities for Financial Intelligence System
"""

import logging
from pythonjsonlogger import jsonlogger
from config import settings


def setup_logger(name: str) -> logging.Logger:
    """
    Set up a logger with JSON formatting

    Args:
        name: Logger name

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)

    if not logger.handlers:
        # Set log level
        log_level = getattr(logging, settings.LOG_LEVEL)
        logger.setLevel(log_level)

        # Create console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)

        # Create formatter
        if settings.DEBUG:
            # Use simple format for debugging
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
        else:
            # Use JSON format for production
            formatter = jsonlogger.JsonFormatter()

        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    return logger
