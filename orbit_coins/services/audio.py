"""Sound effects, their volume and muting."""

from pathlib import Path

from pgzero.loaders import sounds
from pygame import mixer

SOUNDS_DIRECTORY = Path(__file__).resolve().parents[2] / "sounds"
MUSIC_CHANNEL_COUNT = 4


class SoundBoard:
    """Play cues at the chosen volume unless muted."""

    def __init__(self) -> None:
        self.is_muted = False
        self.volume = 1.0
        self._preloaded = False

    def toggle_mute(self) -> None:
        """Mute or unmute, cutting off the effects that are playing."""
        self.is_muted = not self.is_muted
        if self.is_muted and mixer.get_init():
            for index in range(MUSIC_CHANNEL_COUNT, mixer.get_num_channels()):
                mixer.Channel(index).stop()

    def preload(self) -> None:
        """Load every cue once and keep the first channels for music."""
        if self._preloaded or not mixer.get_init():
            return
        self._preloaded = True
        mixer.set_num_channels(MUSIC_CHANNEL_COUNT + 16)
        mixer.set_reserved(MUSIC_CHANNEL_COUNT)
        for cue_path in SOUNDS_DIRECTORY.glob("*.wav"):
            getattr(sounds, cue_path.stem)

    def play(self, cue_name: str) -> None:
        """Play one cue by file name."""
        if self.is_muted or self.volume <= 0 or not mixer.get_init():
            return
        cue = getattr(sounds, cue_name)
        cue.set_volume(self.volume)
        cue.play()


_BOARD = SoundBoard()


def is_muted() -> bool:
    """Whether sound is off."""
    return _BOARD.is_muted


def toggle_mute() -> None:
    """Mute or unmute."""
    _BOARD.toggle_mute()


def set_sound_volume(share: float) -> None:
    """Loudness of the effects, from 0 to 1."""
    _BOARD.volume = share


def preload_sounds() -> None:
    """Load every cue once so the first play never stalls a frame."""
    _BOARD.preload()


def play_sound(cue_name: str) -> None:
    """Play one cue by file name."""
    _BOARD.play(cue_name)
