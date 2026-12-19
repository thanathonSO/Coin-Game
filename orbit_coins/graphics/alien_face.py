"""Expressions of the alien pilot."""

from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum, auto
from functools import cache, lru_cache, partial
from math import sin

from pygame import Rect, Surface

from orbit_coins.core.events import CoinEvent
from orbit_coins.core.game import LEVEL_BANNER_SECONDS, CoinGame
from orbit_coins.graphics.art import art
from orbit_coins.graphics.easing import clamp
from orbit_coins.graphics.shapes import (
    circle,
    line,
    lines,
    polygon,
    rect,
    register_canvas_surface,
)

SCREEN_COLOR = (21, 52, 73)
PUPIL_COLOR = (70, 140, 150)
EYE_COLOR = (220, 255, 240)
MOUTH_COLOR = (116, 236, 196)
TEAR_COLOR = (140, 205, 255)
EYE_CENTERS = ((20, 30), (38, 30))
MOUTH_CENTER = (29, 34)
ERASED_AREAS = (Rect(14, 24, 12, 12), Rect(32, 24, 12, 12), Rect(24, 31, 10, 7))
GAZE_RANGE_PIXELS = (80, 200)
BLINK_PERIODS_SECONDS = (3.4, 5.3)
BLINK_SECONDS = 0.11
BLINK_PHASE_SECONDS = 1.3
ANIMATION_STEPS_PER_SECOND = 20
THREAT_HALF_WIDTH = 55
THREAT_DEPTH = 110
TEAR_START_STEP = 3
TEAR_FALL_STEPS = 3
TEAR_MAX_DROP = 4
HIGH_COMBO_MULTIPLIER = 3


class Mood(Enum):
    """Expression to show."""

    NEUTRAL = auto()
    HAPPY = auto()
    EXCITED = auto()
    SAD = auto()
    OUCH = auto()
    SURPRISED = auto()
    WORRIED = auto()


EVENT_MOODS = {
    CoinEvent.PERFECT_CATCH: (Mood.EXCITED, 0.6),
    CoinEvent.CLOSE_CALL: (Mood.EXCITED, 0.6),
    CoinEvent.NEAR_MISS: (Mood.SURPRISED, 0.45),
    CoinEvent.MAGNET_COLLECTED: (Mood.EXCITED, 0.6),
    CoinEvent.SHIELD_COLLECTED: (Mood.EXCITED, 0.6),
    CoinEvent.SHIELD_BLOCKED: (Mood.SURPRISED, 0.5),
    CoinEvent.LIFE_GAINED: (Mood.HAPPY, 0.6),
    CoinEvent.GOLD_CAUGHT: (Mood.HAPPY, 0.5),
    CoinEvent.BONUS_CAUGHT: (Mood.HAPPY, 0.5),
    CoinEvent.RAINBOW_CAUGHT: (Mood.EXCITED, 0.6),
    CoinEvent.FRENZY_STARTED: (Mood.EXCITED, 0.8),
    CoinEvent.HAZARD_CLEARED: (Mood.EXCITED, 0.9),
    CoinEvent.FAKE_CAUGHT: (Mood.OUCH, 0.45),
    CoinEvent.GOLD_MISSED: (Mood.SAD, 0.76),
    CoinEvent.COMBO_BROKEN: (Mood.SAD, 0.76),
}
ANIMATED_MOODS = (Mood.SAD, Mood.EXCITED)
BLINKING_MOODS = (Mood.NEUTRAL, Mood.WORRIED, Mood.SURPRISED)


@dataclass(frozen=True)
class Face:
    """Everything that decides how the face looks in one frame."""

    mood: Mood
    gaze_x: int = 0
    gaze_y: int = 0
    is_blinking: bool = False
    animation_step: int = 0


def face_for(game: CoinGame, visual_time: float) -> Face:
    """Choose the face that matches the game right now."""
    mood, mood_age = _current_mood(game)
    animation_step = (
        int(mood_age * ANIMATION_STEPS_PER_SECOND) if mood in ANIMATED_MOODS else 0
    )
    gaze_x, gaze_y = _gaze_toward_gold(game)
    is_blinking = mood in BLINKING_MOODS and _is_blink_time(visual_time)
    return Face(mood, gaze_x, gaze_y, is_blinking, animation_step)


def _current_mood(game: CoinGame) -> tuple[Mood, float]:
    for feedback in reversed(game.feedback):
        mood, hold_seconds = EVENT_MOODS.get(feedback.event, (None, 0.0))
        if mood is not None and feedback.age_seconds < hold_seconds:
            return _excite_on_high_combo(game, mood), feedback.age_seconds
    if game.is_frenzy:
        return Mood.EXCITED, game.timers.elapsed_seconds
    if game.timers.level_banner_seconds > 0 and game.stats.gold_coins_caught > 0:
        return Mood.EXCITED, LEVEL_BANNER_SECONDS - game.timers.level_banner_seconds
    if game.stats.lives == 1 or game.hazard.is_warning or game.hazard.is_active:
        return Mood.WORRIED, 0.0
    if _is_threatened(game):
        return Mood.SURPRISED, 0.0
    return Mood.NEUTRAL, 0.0


def _excite_on_high_combo(game: CoinGame, mood: Mood) -> Mood:
    is_high_combo = game.stats.combo.multiplier >= HIGH_COMBO_MULTIPLIER
    return Mood.EXCITED if mood is Mood.HAPPY and is_high_combo else mood


def _is_threatened(game: CoinGame) -> bool:
    return any(
        decoy.is_released
        and abs(decoy.actor.x - game.player.actor.x) < THREAT_HALF_WIDTH
        and 0 < game.player.actor.top - decoy.actor.bottom < THREAT_DEPTH
        for decoy in game.all_decoys
    )


def _gaze_toward_gold(game: CoinGame) -> tuple[int, int]:
    coin = game.drops.gold_coin
    if not coin.is_released or game.is_game_over:
        return 0, 0
    reach_x, reach_y = GAZE_RANGE_PIXELS
    offset_x = (coin.actor.x - game.player.actor.x) / reach_x
    offset_y = (coin.actor.y - game.player.actor.y) / reach_y
    return round(2 * clamp(offset_x, -1.0)), round(clamp(offset_y, -1.0))


def _is_blink_time(visual_time: float) -> bool:
    return any(
        (visual_time + (index + 1) * BLINK_PHASE_SECONDS) % period < BLINK_SECONDS
        for index, period in enumerate(BLINK_PERIODS_SECONDS)
    )


@cache
def _blank_alien() -> Surface:
    sprite = art("alien").copy()
    register_canvas_surface(sprite)
    for area in ERASED_AREAS:
        rect(sprite, SCREEN_COLOR, area)
    return sprite


@lru_cache(maxsize=512)
def alien_sprite(face: Face) -> Surface:
    """Paint the alien with this face."""
    sprite = _blank_alien().copy()
    register_canvas_surface(sprite)
    paint_eyes, paint_mouth = _PAINTERS[face.mood]
    paint_eyes(sprite, face)
    paint_mouth(sprite, face)
    return sprite


def _round_eyes(
    sprite: Surface, face: Face, radius: int, pupil_size: int, *, droop: bool = False
) -> None:
    travel = radius - 1
    pupil_offset_x = max(-travel, min(travel, face.gaze_x))
    pupil_offset_y = 1 if droop else max(-1, min(1, face.gaze_y))
    for side, (center_x, center_y) in zip((-1, 1), EYE_CENTERS, strict=True):
        if face.is_blinking:
            left, right = center_x - radius, center_x + radius
            line(sprite, EYE_COLOR, (left, center_y), (right, center_y), 2)
            continue
        circle(sprite, EYE_COLOR, (center_x, center_y), radius)
        pupil = (center_x + pupil_offset_x, center_y + pupil_offset_y)
        pupil_corner = (pupil[0] - pupil_size // 2, pupil[1] - pupil_size // 2)
        rect(sprite, PUPIL_COLOR, Rect(pupil_corner, (pupil_size, pupil_size)))
        if droop:
            _draw_eyelid(sprite, center_x, center_y, side)


def _draw_eyelid(sprite: Surface, center_x: int, center_y: int, side: int) -> None:
    outer_x, inner_x = center_x + side * 5, center_x - side * 5
    lid = (
        (outer_x, center_y - 7),
        (inner_x, center_y - 7),
        (inner_x, center_y - 4),
        (outer_x, center_y - 1),
    )
    polygon(sprite, SCREEN_COLOR, lid)


def _happy_eyes(sprite: Surface, _face: Face) -> None:
    for center_x, center_y in EYE_CENTERS:
        arch = ((center_x - 3, center_y + 1), (center_x, center_y - 2))
        lines(sprite, EYE_COLOR, False, [*arch, (center_x + 3, center_y + 1)], 2)


def _sparkle_eyes(sprite: Surface, face: Face) -> None:
    reach = 3.5 + 0.9 * sin(face.animation_step * 1.2)
    waist = reach * 0.35
    for center_x, center_y in EYE_CENTERS:
        star = (
            (center_x, center_y - reach),
            (center_x + waist, center_y - waist),
            (center_x + reach, center_y),
            (center_x + waist, center_y + waist),
            (center_x, center_y + reach),
            (center_x - waist, center_y + waist),
            (center_x - reach, center_y),
            (center_x - waist, center_y - waist),
        )
        polygon(sprite, EYE_COLOR, star)


def _ouch_eyes(sprite: Surface, _face: Face) -> None:
    for side, (center_x, center_y) in zip((1, -1), EYE_CENTERS, strict=True):
        tip = (center_x + 2 * side, center_y)
        arms = [
            (center_x - 3 * side, center_y - 3),
            tip,
            (center_x - 3 * side, center_y + 3),
        ]
        lines(sprite, EYE_COLOR, False, arms, 2)


def _sad_eyes(sprite: Surface, face: Face) -> None:
    _round_eyes(sprite, face, radius=3, pupil_size=2, droop=True)
    _draw_tear(sprite, face.animation_step)


def _draw_tear(sprite: Surface, animation_step: int) -> None:
    if animation_step < TEAR_START_STEP:
        return
    drop = min(TEAR_MAX_DROP, (animation_step - TEAR_START_STEP) // TEAR_FALL_STEPS)
    center_x, center_y = EYE_CENTERS[1]
    rect(sprite, TEAR_COLOR, Rect(center_x + 2, center_y + 4 + drop, 2, 2))


def _mouth_points(*offsets: tuple[int, int]) -> list[tuple[int, int]]:
    center_x, center_y = MOUTH_CENTER
    return [(center_x + dx, center_y + dy) for dx, dy in offsets]


def _flat_mouth(sprite: Surface, _face: Face) -> None:
    center_x, center_y = MOUTH_CENTER
    rect(sprite, MOUTH_COLOR, Rect(center_x - 3, center_y - 1, 6, 2))


def _smile(sprite: Surface, _face: Face) -> None:
    points = _mouth_points((-4, -1), (-2, 2), (2, 2), (4, -1))
    lines(sprite, MOUTH_COLOR, False, points, 2)


def _open_smile(sprite: Surface, _face: Face) -> None:
    points = _mouth_points((-5, -1), (5, -1), (4, 2), (2, 4), (-2, 4), (-4, 2))
    polygon(sprite, MOUTH_COLOR, points)


def _frown(sprite: Surface, _face: Face) -> None:
    points = _mouth_points((-4, 2), (-2, -1), (2, -1), (4, 2))
    lines(sprite, MOUTH_COLOR, False, points, 2)


def _wavy_mouth(sprite: Surface, _face: Face) -> None:
    points = _mouth_points((-5, 1), (-3, -1), (-1, 1), (1, -1), (3, 1), (5, -1))
    lines(sprite, MOUTH_COLOR, False, points, 2)


def _round_mouth(sprite: Surface, _face: Face) -> None:
    center_x, center_y = MOUTH_CENTER
    circle(sprite, MOUTH_COLOR, (center_x, center_y + 1), 3, 1)


def _worried_mouth(sprite: Surface, _face: Face) -> None:
    points = _mouth_points((-3, 0), (-1, 1), (1, 0), (3, 1))
    lines(sprite, MOUTH_COLOR, False, points, 1)


Painter = Callable[[Surface, Face], None]
_PAINTERS: dict[Mood, tuple[Painter, Painter]] = {
    Mood.NEUTRAL: (partial(_round_eyes, radius=3, pupil_size=2), _flat_mouth),
    Mood.HAPPY: (_happy_eyes, _smile),
    Mood.EXCITED: (_sparkle_eyes, _open_smile),
    Mood.SAD: (_sad_eyes, _frown),
    Mood.OUCH: (_ouch_eyes, _wavy_mouth),
    Mood.SURPRISED: (partial(_round_eyes, radius=4, pupil_size=2), _round_mouth),
    Mood.WORRIED: (partial(_round_eyes, radius=4, pupil_size=3), _worried_mouth),
}
