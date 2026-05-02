"""Logging setup using loguru."""

from __future__ import annotations

import sys
from pathlib import Path

from loguru import logger


def setup_logging(log_dir: Path | None = None, level: str = "INFO") -> None:
    """Configure loguru logger.

    Args:
        log_dir: Directory for log files. Defaults to ./logs
        level: Log level (DEBUG, INFO, WARNING, ERROR)
    """
    if log_dir is None:
        log_dir = Path("logs")

    log_dir.mkdir(exist_ok=True)

    # Remove default handler
    logger.remove()

    # Console handler
    logger.add(
        sys.stderr,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {module} | {message}",
        level=level,
        colorize=True,
    )

    # File handler with rotation
    logger.add(
        log_dir / "orr_scheduler_{time:YYYY-MM-DD}.log",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {module} | {message}",
        level=level,
        rotation="10 MB",
        retention="7 days",
        encoding="utf-8",
    )

    logger.info(f"Logging initialized at level {level}")
