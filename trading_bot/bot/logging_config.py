"""Logging configuration for the trading bot."""

from logging.handlers import RotatingFileHandler
import logging
from pathlib import Path

LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
MAX_LOG_BYTES = 5 * 1024 * 1024
BACKUP_COUNT = 3


def setup_logging() -> None:
    """Configure application logging with a rotating file handler."""
    project_root = Path(__file__).resolve().parents[1]
    log_dir = project_root / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "trading_bot.log"

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    if _has_handler(root_logger, log_file):
        return

    file_handler = RotatingFileHandler(
        filename=log_file,
        maxBytes=MAX_LOG_BYTES,
        backupCount=BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setFormatter(logging.Formatter(LOG_FORMAT))
    root_logger.addHandler(file_handler)


def _has_handler(logger: logging.Logger, log_file: Path) -> bool:
    for handler in logger.handlers:
        if isinstance(handler, RotatingFileHandler):
            if Path(handler.baseFilename) == log_file:
                return True
    return False

