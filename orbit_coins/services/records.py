"""Best score saved on disk."""

import json
from contextlib import suppress
from pathlib import Path

_RECORD_FILE = Path(__file__).resolve().parents[2] / "best_score.json"


def load_best_score() -> int:
    """Read the best score, or 0 if there is none."""
    try:
        return int(json.loads(_RECORD_FILE.read_text())["best_score"])
    except (OSError, ValueError, KeyError, TypeError):
        return 0


def save_best_score(score: int) -> None:
    """Write the best score, ignoring file errors."""
    with suppress(OSError):
        _RECORD_FILE.write_text(json.dumps({"best_score": score}))
