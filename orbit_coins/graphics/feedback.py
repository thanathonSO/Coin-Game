"""Short effects and floating labels for game events."""

from math import cos, sin, tau
from typing import NamedTuple

from pgzero.screen import Screen
from pygame import Color, Rect
from pygame.draw import circle, ellipse, line, polygon, rect

from orbit_coins.config import WINDOW_WIDTH
from orbit_coins.core.events import FEEDBACK_DURATION_SECONDS, CoinEvent, CoinFeedback
from orbit_coins.core.game import FAKE_COIN_PENALTY
from orbit_coins.graphics.easing import clamp
from orbit_coins.graphics.palette import TEXT_OUTLINE
from orbit_coins.services.typography import DISPLAY_FONT


class FeedbackStyle(NamedTuple):
    """Label and colors of one kind of event."""

    default_label: str | None
    bright: str
    accent: str
    label_lift: int = 17


FEEDBACK_STYLE = {
    CoinEvent.GOLD_CAUGHT: FeedbackStyle(None, "#ffe39a", "#cc9348"),
    CoinEvent.FAKE_CAUGHT: FeedbackStyle(
        f"\N{MINUS SIGN}{FAKE_COIN_PENALTY}", "#ff9bb1", "#b75b8d"
    ),
    CoinEvent.GOLD_MISSED: FeedbackStyle(
        "\N{MINUS SIGN}1 life", "#ffb3a0", "#d78b40", 35
    ),
    CoinEvent.DECOY_LANDED: FeedbackStyle(None, "#ffaacb", "#a05db8"),
    CoinEvent.COMBO_UP: FeedbackStyle(None, "#9cf5d3", "#46b9a0"),
    CoinEvent.LIFE_GAINED: FeedbackStyle(None, "#ffb3c4", "#e0607f", 60),
    CoinEvent.COMBO_BROKEN: FeedbackStyle(None, "#ff9bb1", "#b75b8d", 38),
    CoinEvent.PERFECT_CATCH: FeedbackStyle(None, "#fff1b3", "#e6b85c"),
    CoinEvent.CLOSE_CALL: FeedbackStyle(None, "#ffc58a", "#e0803c", 52),
    CoinEvent.BONUS_CAUGHT: FeedbackStyle(None, "#a8e6ff", "#3fa7e6"),
    CoinEvent.BONUS_MISSED: FeedbackStyle(None, "#8fd3f5", "#3f7fc8"),
    CoinEvent.RAINBOW_CAUGHT: FeedbackStyle(None, "#ffd9fa", "#b98cff"),
    CoinEvent.FRENZY_STARTED: FeedbackStyle(None, "#ffe3fb", "#c58cff", 64),
    CoinEvent.HAZARD_CLEARED: FeedbackStyle(None, "#ffe9b0", "#ff9a5c", 64),
}
SHOCKWAVE_SPARK_EVENTS = (
    CoinEvent.COMBO_UP,
    CoinEvent.FRENZY_STARTED,
    CoinEvent.HAZARD_CLEARED,
)
IMPACT_RIPPLE_SECONDS = 0.24
IMPACT_FLASH_SECONDS = 0.1
SHARD_FADE_SECONDS = 0.54
PERFECT_FLASH_SECONDS = 0.08
PERFECT_PUNCH_SECONDS = 0.14
PERFECT_PUNCH_ZOOM = 0.022
FADE_COLOR = Color("#191d34")
SHARD_VELOCITIES = (
    (-160, -76),
    (-109, -110),
    (-87, -178),
    (-35, -125),
    (-22, -192),
    (25, -161),
    (58, -110),
    (83, -176),
    (119, -106),
    (155, -68),
)


def feedback_strength(events: list[CoinFeedback], event: CoinEvent) -> float:
    """Fading strength, 1 to 0, of the newest matching event."""
    for feedback in reversed(events):
        if feedback.event is event:
            return max(0, 1 - feedback.age_seconds / 0.3)
    return 0.0


def feedback_age(events: list[CoinFeedback], event: CoinEvent) -> float | None:
    """Seconds since the newest matching event, if any."""
    for feedback in reversed(events):
        if feedback.event is event:
            return feedback.age_seconds
    return None


def perfect_flash_strength(events: list[CoinFeedback]) -> float:
    """Ship flash strength after a perfect catch."""
    age = feedback_age(events, CoinEvent.PERFECT_CATCH)
    if age is None:
        return 0.0
    return max(0.0, 1 - age / PERFECT_FLASH_SECONDS)


def perfect_punch_zoom(events: list[CoinFeedback]) -> float:
    """Camera zoom after a perfect catch."""
    age = feedback_age(events, CoinEvent.PERFECT_CATCH)
    if age is None:
        return 1.0
    return 1 + PERFECT_PUNCH_ZOOM * max(0.0, 1 - age / PERFECT_PUNCH_SECONDS) ** 2


def draw_feedback(screen: Screen, events: list[CoinFeedback]) -> None:
    """Draw the effect and label of every recent event."""
    for feedback in events:
        style = FEEDBACK_STYLE[feedback.event]
        progress = feedback.age_seconds / FEEDBACK_DURATION_SECONDS
        _draw_effect(screen, feedback, style, progress)
        _draw_label(screen, feedback, style, progress)


def _draw_effect(
    screen: Screen, feedback: CoinFeedback, style: FeedbackStyle, progress: float
) -> None:
    if feedback.event is CoinEvent.GOLD_MISSED:
        _draw_gold_impact(screen, feedback, style.accent)
    elif feedback.event in (CoinEvent.DECOY_LANDED, CoinEvent.BONUS_MISSED):
        _draw_decoy_dissolve(screen, feedback, style.bright, style.accent)
    elif feedback.event is CoinEvent.PERFECT_CATCH:
        _draw_shockwave(screen, feedback, style.bright, progress)
    else:
        eased = _eased(progress)
        _draw_sparks(screen, feedback, style.bright, style.accent, eased)
        if feedback.event in SHOCKWAVE_SPARK_EVENTS:
            _draw_shockwave(screen, feedback, style.bright, progress)


def _draw_label(
    screen: Screen, feedback: CoinFeedback, style: FeedbackStyle, progress: float
) -> None:
    label = feedback.label or style.default_label
    if label is None:
        return
    center_x, center_y = feedback.position
    opacity = 1 - progress
    screen.draw.text(
        label,
        center=(
            clamp(center_x, 54, WINDOW_WIDTH - 54),
            center_y - style.label_lift - 37 * _eased(progress),
        ),
        fontname=DISPLAY_FONT,
        fontsize=round(26 + 8 * opacity),
        color=style.bright,
        alpha=min(1, 2 * opacity),
        owidth=1,
        ocolor=TEXT_OUTLINE,
    )


def _eased(progress: float) -> float:
    return 1 - (1 - progress) ** 2


def _draw_gold_impact(screen: Screen, feedback: CoinFeedback, accent: str) -> None:
    center_x, floor_y = (round(coordinate) for coordinate in feedback.position)
    age = feedback.age_seconds
    if age < IMPACT_RIPPLE_SECONDS:
        ripple_progress = age / IMPACT_RIPPLE_SECONDS
        radius = round(10 + 37 * ripple_progress)
        ring_color = Color("#ffe8a8").lerp(Color(accent), ripple_progress)
        ring_color = ring_color.lerp(FADE_COLOR, ripple_progress**1.5)
        ellipse(
            screen.surface,
            ring_color,
            Rect(center_x - radius, floor_y - 6, 2 * radius, 8),
            1,
        )
    if age < IMPACT_FLASH_SECONDS:
        flash = Color("#fff4cb").lerp(FADE_COLOR, age / IMPACT_FLASH_SECONDS)
        line(
            screen.surface, flash, (center_x - 11, floor_y), (center_x + 11, floor_y), 2
        )
    _draw_shards(screen, center_x, floor_y, age)


def _draw_shards(screen: Screen, center_x: int, floor_y: int, age: float) -> None:
    fade = min(1.0, age / SHARD_FADE_SECONDS)
    if fade >= 1:
        return
    for index, (velocity_x, velocity_y) in enumerate(SHARD_VELOCITIES):
        shard_y = floor_y - 6 + velocity_y * age + 310 * age**2
        if shard_y > floor_y:
            continue
        shard_x = round(center_x + velocity_x * age)
        shard_y = round(shard_y)
        shard_size = 8 if index in (2, 7) else 4
        size = max(1, round(shard_size * (1 - fade)))
        skew = round(sin(index + age * 16) * size)
        ink = Color("#ffd17a" if index % 2 else "#fff1b3").lerp(FADE_COLOR, fade)
        polygon(
            screen.surface,
            ink,
            (
                (shard_x - size, shard_y + skew),
                (shard_x + skew, shard_y - size),
                (shard_x + size, shard_y + size),
            ),
        )


def _draw_decoy_dissolve(
    screen: Screen, feedback: CoinFeedback, bright: str, accent: str
) -> None:
    progress = min(1.0, feedback.age_seconds / 0.38)
    if progress >= 1:
        return
    center_x, floor_y = feedback.position
    ease_out = 1 - (1 - progress) ** 2
    for index in range(13):
        spread = (index - 6) * (2.0 + 3.2 * ease_out)
        lift = 4 + index % 4 * 4 + (11 + index % 5 * 6) * ease_out
        x = round(center_x + spread + 2 * sin(index + progress * 6))
        y = round(floor_y - lift)
        size = max(1, round(4 * (1 - progress)))
        ink = Color(bright if index % 3 == 0 else accent).lerp(FADE_COLOR, progress)
        rect(screen.surface, ink, Rect(x, y, size + index % 2, size))


def _draw_shockwave(
    screen: Screen, feedback: CoinFeedback, color: str, progress: float
) -> None:
    radius = round(16 + 58 * (1 - (1 - progress) ** 2))
    ink = Color(color).lerp(FADE_COLOR, progress)
    center = tuple(round(coordinate) for coordinate in feedback.position)
    circle(screen.surface, ink, center, radius, 2)


def _draw_sparks(
    screen: Screen, feedback: CoinFeedback, bright: str, accent: str, eased: float
) -> None:
    center_x, center_y = feedback.position
    is_gold = feedback.event in (CoinEvent.GOLD_CAUGHT, CoinEvent.BONUS_CAUGHT)
    for spark_index in range(10):
        angle = spark_index * tau / 10 + (0.28 if is_gold else 0.0)
        travel = 9 + (22 + 7 * (spark_index % 4)) * eased
        spark_x = round(center_x + cos(angle) * travel)
        spark_y = round(center_y + sin(angle) * travel + 10 * eased**2)
        color = Color(bright if spark_index % 2 == 0 else accent).lerp(
            Color("#151c33"), eased
        )
        size = max(1, round(4 * (1 - eased) + spark_index % 2))
        if is_gold:
            _draw_diamond(screen, (spark_x, spark_y), size, color)
        else:
            _draw_streak(screen, (spark_x, spark_y), angle, size, color)


def _draw_diamond(
    screen: Screen, center: tuple[int, int], size: int, color: Color
) -> None:
    x, y = center
    polygon(
        screen.surface,
        color,
        ((x, y - size * 2), (x + size, y), (x, y + size * 2), (x - size, y)),
    )


def _draw_streak(
    screen: Screen, start: tuple[int, int], angle: float, size: int, color: Color
) -> None:
    tip = (start[0] + round(5 * cos(angle)), start[1] + round(5 * sin(angle)))
    line(screen.surface, color, start, tip, size)
