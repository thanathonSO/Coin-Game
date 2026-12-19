"""Best score and personal records saved on disk."""

import json
import os
import sys
from contextlib import suppress
from pathlib import Path

STAT_RECORD_NAMES = ("level", "gold", "perfect", "combo")


def _record_file() -> Path:
    if getattr(sys, "frozen", False):
        local_data = Path(os.environ.get("LOCALAPPDATA", str(Path.home())))
        return local_data / "OrbitCoins" / "best_score.json"
    return Path(__file__).resolve().parents[2] / "best_score.json"


def _read_records() -> dict:
    try:
        records = json.loads(_record_file().read_text())
    except (OSError, ValueError):
        return {}
    return records if isinstance(records, dict) else {}


def _write_records(changes: dict[str, int]) -> None:
    with suppress(OSError):
        records = _read_records() | changes
        record_file = _record_file()
        record_file.parent.mkdir(parents=True, exist_ok=True)
        record_file.write_text(json.dumps(records))


def _whole_number(value: object) -> int:
    try:
        return max(0, int(value))
    except (ValueError, TypeError):
        return 0


def load_best_score() -> int:
    """Read the best score, or 0 if there is none."""
    return _whole_number(_read_records().get("best_score"))


def save_best_score(score: int) -> None:
    """Write the best score, keeping the other records."""
    _write_records({"best_score": score})


def load_stat_records() -> dict[str, int]:
    """Read the best level, gold, perfect catches and combo of any round."""
    records = _read_records()
    return {name: _whole_number(records.get(name)) for name in STAT_RECORD_NAMES}


def save_stat_records(stat_records: dict[str, int]) -> None:
    """Write the personal records, keeping the best score."""
    _write_records(stat_records)
