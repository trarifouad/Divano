"""
Logger Configuration
"""

import logging
from pathlib import Path
from config.settings import Settings


def setup_logger(name: str = None) -> logging.Logger:
    """Setup and configure logger"""
    Settings.ensure_directories()

    # Get logger
    logger = logging.getLogger(name or "costume_rental")
    logger.setLevel(getattr(logging, Settings.LOG_LEVEL))

    # Avoid duplicate handlers
    if logger.handlers:
        return logger

    # File handler
    file_handler = logging.FileHandler(Settings.LOG_PATH)
    file_handler.setLevel(logging.DEBUG)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    # Formatter
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger
