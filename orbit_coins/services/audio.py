"""Sound effects and muting."""

from pathlib import Path

from pgzero.loaders import sounds
from pygame import mixer

SOUNDS_DIRECTORY = Path(__file__).resolve().parents[2] / "sounds"


class SoundBoard:
    """Play cues unless muted."""

    def __init__(self) -> None:
        self.is_muted = False
        self._preloaded = False

    def toggle_mute(self) -> None:
        """Mute or unmute, stopping sounds on mute."""
        self.is_muted = not self.is_muted
        if self.is_muted and mixer.get_init():
            mixer.stop()

    def preload(self) -> None:
        """Load every cue once."""
        if self._preloaded or not mixer.get_init():
            return
        self._preloaded = True
        for cue_path in SOUNDS_DIRECTORY.glob("*.wav"):
            getattr(sounds, cue_path.stem)

    def play(self, cue_name: str) -> None:
        """Play one cue by file name."""
        if not self.is_muted and mixer.get_init():
            getattr(sounds, cue_name).play()


_BOARD = SoundBoard()


def is_muted() -> bool:
    """Whether sound is off."""
    return _BOARD.is_muted


def toggle_mute() -> None:
    """Mute or unmute."""
    _BOARD.toggle_mute()


def preload_sounds() -> None:
    """Load every cue once so the first play never stalls a frame."""
    _BOARD.preload()


def play_sound(cue_name: str) -> None:
    """Play one cue by file name."""
    _BOARD.play(cue_name)
