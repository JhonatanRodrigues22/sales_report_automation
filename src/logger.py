from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path

from src.paths import logs_dir


def build_logger() -> logging.Logger:
    log_path = logs_dir()

    logger = logging.getLogger("sales_automation")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    filename = datetime.now().strftime("run_%Y%m%d_%H%M%S.log")
    file_path = Path(log_path) / filename

    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    file_handler = logging.FileHandler(file_path, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger
