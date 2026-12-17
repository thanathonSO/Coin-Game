"""Paths of the game fonts."""

from pathlib import Path

_FONT_DIRECTORY = Path(__file__).resolve().parents[2] / "fonts"
DISPLAY_FONT = str(_FONT_DIRECTORY / "barlow_condensed_extrabold_italic.ttf")
UI_FONT = str(_FONT_DIRECTORY / "barlow_semibold.ttf")
