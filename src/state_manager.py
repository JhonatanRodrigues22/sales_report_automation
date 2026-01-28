from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from src.paths import state_dir


@dataclass(frozen=True)
class RunState:
    last_file_id: str | None


def _state_path() -> Path:
    return state_dir() / "state.json"


def load_state() -> RunState:
    path = _state_path()
    if not path.exists():
        return RunState(last_file_id=None)

    try:
        raw = path.read_text(encoding="utf-8").strip()
        if not raw:
            return RunState(last_file_id=None)

        data = json.loads(raw)
        return RunState(last_file_id=data.get("last_file_id"))
    except Exception:
        return RunState(last_file_id=None)


def save_state(state: RunState) -> None:
    path = _state_path()
    payload = {"last_file_id": state.last_file_id}
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def build_file_id(file_path: Path) -> str:
    st = file_path.stat()
    return f"{file_path.name}|{int(st.st_mtime)}|{st.st_size}"
