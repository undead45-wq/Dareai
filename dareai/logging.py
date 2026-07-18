from __future__ import annotations

import logging
from typing import Optional


def configure_logging(level: Optional[int] = None) -> logging.Logger:
    """Configure a shared logger for DareCode AI components."""
    logger = logging.getLogger("dareai")
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.setLevel(level or logging.INFO)
    logger.propagate = False
    return logger


LOGGER = configure_logging()
