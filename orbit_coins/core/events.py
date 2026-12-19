"""Things that happen in a round that the screen reacts to."""

from dataclasses import dataclass
from enum import Enum, auto

FEEDBACK_DURATION_SECONDS = 0.76


class CoinEvent(Enum):
    """Kind of thing that happened."""

    GOLD_CAUGHT = auto()
    FAKE_CAUGHT = auto()
    GOLD_MISSED = auto()
    DECOY_LANDED = auto()
    COMBO_UP = auto()
    LIFE_GAINED = auto()
    COMBO_BROKEN = auto()
    PERFECT_CATCH = auto()
    CLOSE_CALL = auto()
    NEAR_MISS = auto()
    BONUS_CAUGHT = auto()
    BONUS_MISSED = auto()
    RAINBOW_CAUGHT = auto()
    FRENZY_STARTED = auto()
    HAZARD_CLEARED = auto()
    MAGNET_COLLECTED = auto()
    SHIELD_COLLECTED = auto()
    SHIELD_BLOCKED = auto()


@dataclass
class CoinFeedback:
    """One event, where it happened and how long ago."""

    event: CoinEvent
    position: tuple[float, float]
    label: str | None = None
    age_seconds: float = 0.0
    rainbow: bool = False
    comet: bool = False
