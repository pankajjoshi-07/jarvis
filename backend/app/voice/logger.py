"""
Aegis AI Voice Core Logging Module.
Provides structured logging capabilities for speech, wakeword, and audio services.
Logs to both console and a local voice log file.
"""

import os
import sys
import logging
from logging.handlers import RotatingFileHandler

# Define logs location
LOG_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../logs"))
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "voice.log")

# Create a custom logger
logger = logging.getLogger("AegisVoice")
logger.setLevel(logging.DEBUG)

# Prevents duplicate log handlers if module reloads
if not logger.handlers:
    # Console formatting and handler
    console_formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(filename)s:%(lineno)d]: %(message)s",
        datefmt="%H:%M:%S"
    )
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(console_formatter)

    # File rotating formatting and handler (max 50MB file, keeping 3 copies)
    file_formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(name)s] [%(filename)s:%(lineno)d]: %(message)s"
    )
    file_handler = RotatingFileHandler(LOG_FILE, maxBytes=50 * 1024 * 1024, backupCount=3, encoding="utf-8")
    file_handler.setLevel(logging.WARNING)
    file_handler.setFormatter(file_formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

def get_voice_logger():
    """Returns the central Voice module logger instance."""
    return logger
