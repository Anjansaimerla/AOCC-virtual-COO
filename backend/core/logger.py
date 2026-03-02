"""Centralized logging for all AOCC agents and services."""

import logging
import sys
from datetime import datetime


def setup_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """Create a formatted logger for a specific module."""
    logger = logging.getLogger(name)
    logger.setLevel(level)

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(level)
        formatter = logging.Formatter(
            "%(asctime)s │ %(name)-20s │ %(levelname)-8s │ %(message)s",
            datefmt="%H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


# Pre-configured loggers
ops_logger = setup_logger("🟢 OPS_AGENT")
a2a_logger = setup_logger("📡 A2A_PROTOCOL")
api_logger = setup_logger("🌐 API")
engine_logger = setup_logger("⚙️  ENGINE")
sales_logger = setup_logger("💰 SALES_AGENT")
support_logger = setup_logger("🎧 SUPPORT_AGENT")
