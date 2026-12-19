"""Short effects and floating labels for game events."""

from math import cos, sin, tau
from typing import NamedTuple

from pygame import Color, Rect

from orbit_coins.config import WINDOW_WIDTH
from orbit_coins.core.events import FEEDBACK_DURATION_SECONDS, CoinEvent, CoinFeedback
from orbit_coins.core.game import FAKE_COIN_PENALTY
from orbit_coins.graphics.canvas import Canvas
from orbit_coins.graphics.easing import clamp
from orbit_coins.graphics.event_icons import EventIcon, draw_icon_label
from orbit_coins.graphics.frenzy_effects import (
    RAINBOW_COLORS,
    draw_frenzy_burst,
    rainbow_label,
)
from orbit_coins.graphics.palette import TEXT_OUTLINE
from orbit_coins.graphics.shapes import circle, ellipse, line, polygon, rect
from orbit_coins.services.typography import DISPLAY_FONT


class FeedbackStyle(NamedTuple):
    """Label and colors of one kind of event."""

    default_label: str | None
    bright: str
    accent: str
    label_lift: int = 17
    icon: EventIcon | None = None


FEEDBACK_STYLE = {
    CoinEvent.GOLD_CAUGHT: FeedbackStyle(
        None, "#ffe39a", "#cc9348", icon=EventIcon.GOLD
    ),
    CoinEvent.FAKE_CAUGHT: FeedbackStyle(
        f"\N{MINUS SIGN}{FAKE_COIN_PENALTY}", "#ff9bb1", "#b75b8d"
    ),
    CoinEvent.GOLD_MISSED: FeedbackStyle(
        "\N{MINUS SIGN}1 life", "#ffb3a0", "#d78b40", 35
    ),
    CoinEvent.DECOY_LANDED: FeedbackStyle(None, "#ffaacb", "#a05db8"),
    CoinEvent.COMBO_UP: FeedbackStyle(None, "#9cf5d3", "#46b9a0"),
    CoinEvent.LIFE_GAINED: FeedbackStyle(
        None, "#ffb3c4", "#e0607f", 100, EventIcon.LIFE_GAIN
    ),
    CoinEvent.COMBO_BROKEN: FeedbackStyle(None, "#ff9bb1", "#b75b8d", 64),
    CoinEvent.PERFECT_CATCH: FeedbackStyle(None, "#fff1b3", "#e6b85c"),
    CoinEvent.CLOSE_CALL: FeedbackStyle(None, "#ffc58a", "#e0803c", 69),
    CoinEvent.NEAR_MISS: FeedbackStyle(None, "#a6f4ff", "#3fb3e0", 44),
    CoinEvent.BONUS_CAUGHT: FeedbackStyle(
        None, "#a8e6ff", "#3fa7e6", icon=EventIcon.BONUS
    ),
    CoinEvent.BONUS_MISSED: FeedbackStyle(None, "#8fd3f5", "#3f7fc8"),
    CoinEvent.RAINBOW_CAUGHT: FeedbackStyle(
        None, "#ffd9fa", "#b98cff", icon=EventIcon.RAINBOW
    ),
    CoinEvent.FRENZY_STARTED: FeedbackStyle(None, "#ffe3fb", "#c58cff"),
    CoinEvent.HAZARD_CLEARED: FeedbackStyle(
        None, "#ffe9b0", "#ff9a5c", icon=EventIcon.CLEARED
    ),
    CoinEvent.MAGNET_COLLECTED: FeedbackStyle(None, "#e2ccff", "#9d6dff", 40),
    CoinEvent.SHIELD_COLLECTED: FeedbackStyle(None, "#ccf9ff", "#3cc8e8", 40),
    CoinEvent.SHIELD_BLOCKED: FeedbackStyle(None, "#d8fbff", "#5fd4f0", 26),
}
SHOCKWAVE_SPARK_EVENTS = (
    CoinEvent.COMBO_UP,
    CoinEvent.HAZARD_CLEARED,
    CoinEvent.MAGNET_COLLECTED,
    CoinEvent.SHIELD_COLLECTED,
    CoinEvent.SHIELD_BLOCKED,
)
IMPACT_RIPPLE_SECONDS = 0.24
IMPACT_FLASH_SECONDS = 0.1
SHARD_FADE_SECONDS = 0.54
NEAR_MISS_STREAK_SECONDS = 0.32
NEAR_MISS_STREAKS = ((0, 34, 0.0), (7, 22, 0.05), (13, 28, 0.02), (19, 16, 0.08))
CLEAR_BADGE_CENTER = (132, 73)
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


def draw_feedback(screen: Canvas, events: list[CoinFeedback]) -> None:
    """Draw the effect and label of every recent event."""
    for feedback in events:
        style = FEEDBACK_STYLE[feedback.event]
        if feedback.comet:
            style = style._replace(bright="#ffd0a0", accent="#cb662f")
        progress = feedback.age_seconds / FEEDBACK_DURATION_SECONDS
        _draw_effect(screen, feedback, style, progress)
        _draw_event_label(screen, feedback, style, progress)


def _draw_effect(
    screen: Canvas, feedback: CoinFeedback, style: FeedbackStyle, progress: float
) -> None:
    if feedback.event is CoinEvent.GOLD_MISSED:
        _draw_gold_impact(screen, feedback, style.accent)
    elif feedback.event in (CoinEvent.DECOY_LANDED, CoinEvent.BONUS_MISSED):
        _draw_decoy_dissolve(screen, feedback, style.bright, style.accent)
    elif feedback.event is CoinEvent.PERFECT_CATCH:
        _draw_shockwave(
            screen, feedback, "#b2f4ff" if feedback.rainbow else style.bright, progress
        )
    elif feedback.event is CoinEvent.FRENZY_STARTED:
        draw_frenzy_burst(screen, feedback.position, feedback.age_seconds)
    elif feedback.event is CoinEvent.NEAR_MISS:
        _draw_near_miss_streaks(screen, feedback, style.bright, style.accent)
    else:
        eased = _eased(progress)
        _draw_sparks(screen, feedback, style.bright, style.accent, eased)
        if feedback.event in SHOCKWAVE_SPARK_EVENTS:
            _draw_shockwave(screen, feedback, style.bright, progress)


def _draw_event_label(
    screen: Canvas, feedback: CoinFeedback, style: FeedbackStyle, progress: float
) -> None:
    label = feedback.label or style.default_label
    if label is None:
        return
    center_x, center_y = feedback.position
    opacity = 1 - progress
    alpha = min(1, 2 * opacity)
    fontsize = round(26 + 8 * opacity)
    label_y = center_y - style.label_lift - 37 * _eased(progress)
    text_style = {
        "fontname": DISPLAY_FONT,
        "fontsize": fontsize,
        "color": style.bright,
        "alpha": alpha,
        "owidth": 1,
        "ocolor": TEXT_OUTLINE,
    }
    image = None
    if feedback.rainbow:
        image = rainbow_label(label, fontsize)
        image.set_alpha(round(255 * alpha))
    if style.icon is None:
        center = (clamp(center_x, 80, WINDOW_WIDTH - 80), label_y)
        if image is None:
            screen.draw.text(label, center=center, **text_style)
        else:
            screen.blit_hires_centered(image, center)
        return
    center = (
        CLEAR_BADGE_CENTER
        if feedback.event is CoinEvent.HAZARD_CLEARED
        else (center_x, label_y)
    )
    draw_icon_label(
        screen, style.icon, label, center, 22, text_image=image, **text_style
    )


def _eased(progress: float) -> float:
    return 1 - (1 - progress) ** 2


def _draw_gold_impact(screen: Canvas, feedback: CoinFeedback, accent: str) -> None:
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


def _draw_shards(screen: Canvas, center_x: int, floor_y: int, age: float) -> None:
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
    screen: Canvas, feedback: CoinFeedback, bright: str, accent: str
) -> None:
    progress = min(1.0, feedback.age_seconds / 0.38)
    if progress >= 1:
        return
    center_x, floor_y = feedback.position
    if feedback.comet and progress < 0.35:
        impact = progress / 0.35
        radius = round(5 + 12 * impact)
        color = Color(accent).lerp(FADE_COLOR, impact)
        line(
            screen.surface,
            color,
            (center_x - radius, floor_y),
            (center_x + radius, floor_y),
        )
    ease_out = 1 - (1 - progress) ** 2
    for index in range(13):
        spread = (index - 6) * (2.0 + 3.2 * ease_out)
        lift = 4 + index % 4 * 4 + (11 + index % 5 * 6) * ease_out
        x = round(center_x + spread + 2 * sin(index + progress * 6))
        y = round(floor_y - lift)
        size = max(1, round(4 * (1 - progress)))
        ink = Color(bright if index % 3 == 0 else accent).lerp(FADE_COLOR, progress)
        rect(screen.surface, ink, Rect(x, y, size + index % 2, size))


def _draw_near_miss_streaks(
    screen: Canvas, feedback: CoinFeedback, bright: str, accent: str
) -> None:
    """Wind lines that rush past the side of the ship the decoy just missed."""
    center_x, center_y = feedback.position
    for index, (offset, length, delay) in enumerate(NEAR_MISS_STREAKS):
        progress = (feedback.age_seconds - delay) / NEAR_MISS_STREAK_SECONDS
        if not 0 <= progress < 1:
            continue
        eased = _eased(progress)
        x = round(center_x + offset - 9)
        head_y = center_y - 30 + 62 * eased
        tail_y = head_y - length * (1 - progress)
        base = (
            Color(*RAINBOW_COLORS[index])
            if feedback.rainbow
            else Color(bright if index % 2 == 0 else accent)
        )
        line(
            screen.surface,
            base.lerp(FADE_COLOR, progress**1.5),
            (x, round(tail_y)),
            (x, round(head_y)),
            2 if index == 0 else 1,
        )


def _draw_shockwave(
    screen: Canvas, feedback: CoinFeedback, color: str, progress: float
) -> None:
    radius = round(16 + 58 * (1 - (1 - progress) ** 2))
    ink = Color(color).lerp(FADE_COLOR, progress)
    center = tuple(round(coordinate) for coordinate in feedback.position)
    circle(screen.surface, ink, center, radius, 2)


def _draw_sparks(
    screen: Canvas, feedback: CoinFeedback, bright: str, accent: str, eased: float
) -> None:
    center_x, center_y = feedback.position
    is_gold = feedback.event in (CoinEvent.GOLD_CAUGHT, CoinEvent.BONUS_CAUGHT)
    for spark_index in range(10):
        angle = spark_index * tau / 10 + (0.28 if is_gold else 0.0)
        travel = 9 + (22 + 7 * (spark_index % 4)) * eased
        spark_x = round(center_x + cos(angle) * travel)
        spark_y = round(center_y + sin(angle) * travel + 10 * eased**2)
        if feedback.rainbow:
            spark_color = Color(*RAINBOW_COLORS[spark_index % len(RAINBOW_COLORS)])
        else:
            spark_color = Color(bright if spark_index % 2 == 0 else accent)
        color = spark_color.lerp(Color("#151c33"), eased)
        size = max(1, round(4 * (1 - eased) + spark_index % 2))
        if is_gold:
            _draw_diamond(screen, (spark_x, spark_y), size, color)
        else:
            _draw_streak(screen, (spark_x, spark_y), angle, size, color)


def _draw_diamond(
    screen: Canvas, center: tuple[int, int], size: int, color: Color
) -> None:
    x, y = center
    polygon(
        screen.surface,
        color,
        ((x, y - size * 2), (x + size, y), (x, y + size * 2), (x - size, y)),
    )


def _draw_streak(
    screen: Canvas, start: tuple[int, int], angle: float, size: int, color: Color
) -> None:
    tip = (start[0] + round(5 * cos(angle)), start[1] + round(5 * sin(angle)))
    line(screen.surface, color, start, tip, size)
