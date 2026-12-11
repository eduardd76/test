"""Structured logging via loguru, configured from settings."""
from __future__ import annotations

import os
import sys

from loguru import logger

_configured = False


def configure_logging(level: str = "DEBUG", log_path: str = "") -> None:
    global _configured
    if _configured:
        return
    logger.remove()
    fmt = (
        "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
        "<level>{message}</level>"
    )
    logger.add(sys.stderr, format=fmt, level=level.upper(), colorize=True)
    if log_path:
        logger.add(log_path, format=fmt, level=level.upper(), rotation="100 MB")
    _configured = True


def get_logger(name: str = "weknora"):
    return logger.bind(module=name)
