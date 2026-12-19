"""Where the player's own files live."""

import os
import sys
from pathlib import Path


def user_data_file(file_name: str) -> Path:
    """Path of a player file: beside the game, or in app data when packaged."""
    if getattr(sys, "frozen", False):
        local_data = Path(os.environ.get("LOCALAPPDATA", str(Path.home())))
        return local_data / "OrbitCoins" / file_name
    return Path(__file__).resolve().parents[2] / file_name
