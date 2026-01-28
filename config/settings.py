from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from src.paths import config_path, default_data_dir, logs_dir


@dataclass(frozen=True)
class Settings:
    reports_dir: str
    log_dir: str
    sender_smtp: str | None
    dry_run: bool


def _default_settings() -> Settings:
    return Settings(
        reports_dir=str(default_data_dir()),
        log_dir=str(logs_dir()),
        sender_smtp=None,
        dry_run=False,
    )


def load_settings() -> Settings:
    path = config_path()
    if not path.exists():
        s = _default_settings()
        save_settings(s)
        return s

    try:
        raw = path.read_text(encoding="utf-8").strip()
        if not raw:
            s = _default_settings()
            save_settings(s)
            return s

        data = json.loads(raw)
        base = _default_settings()

        reports_dir = str(data.get("reports_dir") or base.reports_dir)
        log_dir = str(data.get("log_dir") or base.log_dir)
        sender_smtp = (data.get("sender_smtp") or None)
        dry_run = bool(data.get("dry_run", base.dry_run))

        return Settings(
            reports_dir=reports_dir,
            log_dir=log_dir,
            sender_smtp=sender_smtp,
            dry_run=dry_run,
        )
    except Exception:
        s = _default_settings()
        save_settings(s)
        return s


def save_settings(settings: Settings) -> None:
    path = config_path()
    payload = {
        "reports_dir": settings.reports_dir,
        "log_dir": settings.log_dir,
        "sender_smtp": settings.sender_smtp,
        "dry_run": settings.dry_run,
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
