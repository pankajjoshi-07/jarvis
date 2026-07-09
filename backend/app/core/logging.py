"""
Aegis AI Core Logger Module.
Configs system-wide formatting, file rotation, and console streaming.
"""

import sys
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from app.core.config import settings

LOG_DIR = Path(__file__).parents[3] / "logs"
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "aegis_ai.log"

# Define logging layout format
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(name)s - %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logging() -> None:
    """Configures system-wide logging using RotatingFileHandler and StreamHandler."""
    log_level = logging.DEBUG if settings.app.debug else logging.INFO

    # Custom formatter
    formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)

    # Handlers
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)

    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5,
        encoding="utf-8"
    )
    file_handler.setFormatter(formatter)

    # Root Logger Config
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)

    # Set external libraries log levels to prevent spam
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("sqlalchemy").setLevel(logging.WARNING)

    logging.info("Aegis AI logger initialized. Writing to %s", LOG_FILE.absolute())
