"""Layered background music that follows what is happening in the game."""

from dataclasses import dataclass
from enum import Enum
from logging import getLogger
from math import exp
from pathlib import Path

from pygame import error as pygame_error
from pygame import mixer

from orbit_coins.services.audio import is_muted

MUSIC_DIRECTORY = Path(__file__).resolve().parents[2] / "music"
RISE_SECONDS = 0.35
FALL_SECONDS = 0.8
SILENT_LEVEL = 0.002

_logger = getLogger(__name__)


class Stem(Enum):
    """One looping track. All four share length and tempo, so they stay in step."""

    MENU = "menu_theme"
    BASE = "game_base"
    DRIVE = "game_drive"
    FRENZY = "game_frenzy"


GAME_STEMS = (Stem.BASE, Stem.DRIVE, Stem.FRENZY)


@dataclass(frozen=True)
class MusicMix:
    """How loud each stem should be, from 0 to 1."""

    menu: float = 0.0
    base: float = 0.0
    drive: float = 0.0
    frenzy: float = 0.0

    def level(self, stem: Stem) -> float:
        """Target loudness of one stem."""
        return getattr(self, stem.name.lower())


MENU_MIX = MusicMix(menu=1.0)
SILENCE = MusicMix()


class MusicPlayer:
    """Fades the stems toward a mix on their own reserved channels."""

    def __init__(self) -> None:
        self.volume = 0.6
        self._tracks: dict[Stem, tuple[mixer.Sound, mixer.Channel]] = {}
        self._levels = dict.fromkeys(Stem, 0.0)
        self._mix = SILENCE

    def load(self) -> None:
        """Open the stems once the mixer is running."""
        if self._tracks or not mixer.get_init():
            return
        try:
            for index, stem in enumerate(Stem):
                sound = mixer.Sound(str(MUSIC_DIRECTORY / f"{stem.value}.ogg"))
                self._tracks[stem] = (sound, mixer.Channel(index))
        except (pygame_error, FileNotFoundError) as problem:
            _logger.warning("Music is off: %s", problem)
            self._tracks = {}

    def restart_game_stems(self) -> None:
        """Start the in-game stems together from the top so they line up."""
        for stem in GAME_STEMS:
            self._levels[stem] = 0.0
            self._start(stem)

    def blend_to(self, mix: MusicMix) -> None:
        """Choose the mix to fade toward."""
        self._mix = mix
        if mix.menu > 0:
            self._start(Stem.MENU, restart=False)

    def update(self, delta_seconds: float) -> None:
        """Move each stem's loudness a little toward its target."""
        for stem, (_, channel) in self._tracks.items():
            target = self._mix.level(stem)
            current = self._levels[stem]
            fade_seconds = RISE_SECONDS if target > current else FALL_SECONDS
            current += (target - current) * (1 - exp(-delta_seconds / fade_seconds))
            self._levels[stem] = current
            audible = 0.0 if is_muted() else current * self.volume
            channel.set_volume(audible)
            if current < SILENT_LEVEL and target == 0 and channel.get_busy():
                channel.stop()

    def _start(self, stem: Stem, restart: bool = True) -> None:
        if stem not in self._tracks:
            return
        sound, channel = self._tracks[stem]
        if restart or not channel.get_busy():
            channel.set_volume(0.0)
            channel.play(sound, loops=-1)


_PLAYER = MusicPlayer()


def load_music() -> None:
    """Open the music files."""
    _PLAYER.load()


def set_music_volume(share: float) -> None:
    """Overall music loudness, from 0 to 1."""
    _PLAYER.volume = share


def restart_game_music() -> None:
    """Start the in-game layers from the beginning."""
    _PLAYER.restart_game_stems()


def blend_music(mix: MusicMix) -> None:
    """Fade toward a new mix."""
    _PLAYER.blend_to(mix)


def update_music(delta_seconds: float) -> None:
    """Advance the fades."""
    _PLAYER.update(delta_seconds)
