from pathlib import Path

import pytest
from pgzero import loaders
from pygame import display

from orbit_coins.services import records


@pytest.fixture
def _game_assets(monkeypatch):
    """Allow the game to load its sprites without opening a real window."""
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    display.set_mode((1, 1))
    loaders.set_root(str(Path(__file__).resolve().parents[1] / "my_game.py"))
    try:
        yield
    finally:
        display.quit()


@pytest.fixture
def _round_records(monkeypatch, tmp_path):
    """Keep record testing away from the player's best score."""
    record_file = tmp_path / "best_score.json"
    monkeypatch.setattr(records, "_record_file", lambda: record_file)
    return record_file
