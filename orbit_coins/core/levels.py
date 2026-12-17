"""Level curve and the difficulty settings of each level."""

from dataclasses import dataclass
from functools import cache
from math import isqrt

FIRST_LEVEL_GOLD_REQUIREMENT = 6
BONUS_START_LEVEL = 4
RAINBOW_START_LEVEL = 7
RUSH_LEVEL_INTERVAL = 5
RUSH_GRAVITY_FACTOR = 0.85
DIFFICULTY_PEAK_LEVEL = 15
MAX_DECOYS = 4
DECOY_LEVELS_PER_EXTRA = 2
WIDE_LANE_SPACING = 110
TIGHT_LANE_SPACING = 74
TIGHT_LANES_FROM_LEVEL = 3


@dataclass(frozen=True)
class BonusRules:
    """How bonus coins appear."""

    chance: float
    lag_seconds: float
    rainbow_share: float


@dataclass(frozen=True)
class LevelRules:
    """Difficulty settings of one level."""

    gravity: int
    drop_delay_seconds: tuple[float, float]
    decoy_count: int
    preferred_gold_distance: int
    lane_spacing: int
    bonus: BonusRules
    is_rush: bool


def _blend(start: float, end: float, progress: float) -> float:
    return start + (end - start) * progress


def is_rush_level(level: int) -> bool:
    """Whether the level is a Bonus Rush."""
    return level % RUSH_LEVEL_INTERVAL == 0


def level_start_gold(level: int) -> int:
    """Gold needed to reach a level: each level asks for one more than the last."""
    return (level - 1) * (2 * FIRST_LEVEL_GOLD_REQUIREMENT + level - 2) // 2


def level_for_gold(gold_coins_caught: int) -> int:
    """Level reached with this many gold coins."""
    linear_term = 2 * FIRST_LEVEL_GOLD_REQUIREMENT - 3
    discriminant = linear_term**2 + 8 * (
        FIRST_LEVEL_GOLD_REQUIREMENT - 1 + gold_coins_caught
    )
    return (isqrt(discriminant) - linear_term) // 2


@cache
def build_level_rules(level: int) -> LevelRules:
    """Work out the settings of a level."""
    progress = min(1.0, (level - 1) / (DIFFICULTY_PEAK_LEVEL - 1))
    is_rush = is_rush_level(level)
    gravity_factor = RUSH_GRAVITY_FACTOR if is_rush else 1.0
    return LevelRules(
        gravity=round(_blend(330, 1050, progress) * gravity_factor),
        drop_delay_seconds=(
            _blend(0.10, 0.02, progress),
            _blend(0.46, 0.09, progress),
        ),
        decoy_count=1
        if is_rush
        else min(MAX_DECOYS, 1 + (level - 1) // DECOY_LEVELS_PER_EXTRA),
        preferred_gold_distance=0 if level == 1 else round(_blend(135, 165, progress)),
        lane_spacing=(
            TIGHT_LANE_SPACING if level >= TIGHT_LANES_FROM_LEVEL else WIDE_LANE_SPACING
        ),
        bonus=BonusRules(
            chance=_bonus_chance(level, is_rush),
            lag_seconds=_blend(0.34, 0.26, progress),
            rainbow_share=0.25 if level >= RAINBOW_START_LEVEL else 0.0,
        ),
        is_rush=is_rush,
    )


def _bonus_chance(level: int, is_rush: bool) -> float:
    if level < BONUS_START_LEVEL:
        return 0.0
    if is_rush:
        return 0.9
    return min(0.75, 0.35 + 0.05 * (level - BONUS_START_LEVEL))
