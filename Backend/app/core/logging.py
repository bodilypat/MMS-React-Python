# Medical Management System
# app/core/logging.py

import logging
import sys
from typing import Optional


LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logging(level: Optional[str | int] = None) -> None:
    """Configure application logging once and return the active configuration."""
    if level is None:
        level = logging.INFO

    numeric_level = logging._checkLevel(level)
    root_logger = logging.getLogger()

    if not root_logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(LOG_FORMAT, DATE_FORMAT))
        root_logger.addHandler(handler)

    root_logger.setLevel(numeric_level)

    for logger_name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        logger = logging.getLogger(logger_name)
        logger.setLevel(numeric_level)
        logger.propagate = False

    # The uvicorn loggers need a handler because propagation is disabled.
    uvicorn_handler = logging.StreamHandler(sys.stdout)
    uvicorn_handler.setFormatter(logging.Formatter(LOG_FORMAT, DATE_FORMAT))
    for logger_name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        logger = logging.getLogger(logger_name)
        if not logger.handlers:
            logger.addHandler(uvicorn_handler)
  


    