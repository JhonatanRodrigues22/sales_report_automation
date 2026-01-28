from __future__ import annotations

import os
from pathlib import Path
import sys


APP_NAME = "AutomacaoRelatorios"


def app_is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def user_app_dir() -> Path:
    base = os.getenv("APPDATA") or str(Path.home())
    p = Path(base) / APP_NAME
    p.mkdir(parents=True, exist_ok=True)
    return p


def logs_dir() -> Path:
    p = user_app_dir() / "logs"
    p.mkdir(exist_ok=True)
    return p


def state_dir() -> Path:
    p = user_app_dir() / "state"
    p.mkdir(exist_ok=True)
    return p


def preview_dir() -> Path:
    p = user_app_dir() / "outbox_preview"
    p.mkdir(exist_ok=True)
    return p


def default_data_dir() -> Path:
    p = user_app_dir() / "data"
    p.mkdir(exist_ok=True)
    return p


def config_path() -> Path:
    return user_app_dir() / "config.json"
