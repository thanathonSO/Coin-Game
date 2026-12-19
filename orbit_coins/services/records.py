"""Best score saved on disk."""

import json
import os
import sys
from contextlib import suppress
from pathlib import Path


def _record_file() -> Path:
    if getattr(sys, "frozen", False):
        local_data = Path(os.environ.get("LOCALAPPDATA", str(Path.home())))
        return local_data / "OrbitCoins" / "best_score.json"
    return Path(__file__).resolve().parents[2] / "best_score.json"


def load_best_score() -> int:
    """Read the best score, or 0 if there is none."""
    try:
        return int(json.loads(_record_file().read_text())["best_score"])
    except (OSError, ValueError, KeyError, TypeError):
        return 0


def save_best_score(score: int) -> None:
    """Write the best score, ignoring file errors."""
    with suppress(OSError):
        record_file = _record_file()
        record_file.parent.mkdir(parents=True, exist_ok=True)
        record_file.write_text(json.dumps({"best_score": score}))
