"""Pause and game over overlays."""

from functools import cache, lru_cache
from math import cos, pi, sin, tau
from typing import NamedTuple

from pgzero.loaders import images
from pygame import Color, Rect, Surface
from pygame.transform import smoothscale

from orbit_coins.config import CENTER_X, WINDOW_HEIGHT, WINDOW_WIDTH
from orbit_coins.core.game import CoinGame
from orbit_coins.graphics.canvas import Canvas
from orbit_coins.graphics.easing import clamp, smoothstep
from orbit_coins.graphics.palette import GOLD, LIGHT_TEXT, MINT
from orbit_coins.graphics.shapes import line, polygon, rect
from orbit_coins.graphics.widgets import Action, Button, ButtonGroup, angled_panel
from orbit_coins.services.display import RENDER_SCALE
from orbit_coins.services.typography import DISPLAY_FONT, UI_FONT

PAUSE_PANEL = Rect(91, 101, 538, 337)
RESULTS_PANEL = Rect(82, 28, 556, 496)
RESULTS_TITLE_Y = 88
SCORE_BOX_TOP = 132
SCORE_BOX_SIZE = (217, 84)
RESULTS_MUTED_TEXT = "#bfd0e8"
SHADE_ALPHA = 195
SHADE_FADE_SECONDS = 0.2
COUNT_UP_DELAY_SECONDS = 0.15
COUNT_UP_SECONDS = 0.9
NEW_BEST_REVEAL_SECONDS = COUNT_UP_DELAY_SECONDS + COUNT_UP_SECONDS
STAT_REVEAL_START_SECONDS = 0.55
STAT_REVEAL_STEP_SECONDS = 0.12
STAT_FADE_SECONDS = 0.25
STAT_POP_SECONDS = 0.35
STAT_COUNT_SECONDS = 0.6
STAT_CENTERS_X = (185, 302, 419, 536)
STAT_ICON_SIZE = 40
STAT_ICON_Y = 256
STAT_VALUE_Y = 300
STAT_LABEL_Y = 326
RESULT_STATS = (
    ("result_level", "Level"),
    ("result_gold", "Gold"),
    ("result_perfect", "Perfect"),
    ("result_combo", "Best combo"),
)
BURST_SECONDS = 0.7
BURST_SPARK_COUNT = 14
BURST_TRAVEL_PIXELS = 46
PANEL_COLOR = "#101d34"


class ScoreBox(NamedTuple):
    """Text and colors of one score box."""

    label: str
    value: int
    value_color: str
    label_color: str = RESULTS_MUTED_TEXT


def prepare_results() -> None:
    """Build the cached icons before they are needed."""
    for icon_name, _ in RESULT_STATS:
        _sized_icon(icon_name, STAT_ICON_SIZE * RENDER_SCALE)


def round_buttons(paused: bool) -> ButtonGroup:
    """Buttons for the pause or game over screen."""
    if paused:
        primary = Button(
            Action.RESUME, "Resume", Rect(146, 231, 428, 66), primary=True, font_size=30
        )
        secondary = Button(
            Action.MENU, "Main menu", Rect(146, 323, 428, 58), font_size=27
        )
    else:
        primary = Button(
            Action.RETRY,
            "Play again",
            Rect(126, 366, 468, 60),
            primary=True,
            font_size=30,
        )
        secondary = Button(
            Action.MENU, "Main menu", Rect(126, 440, 468, 54), font_size=27
        )
    return ButtonGroup((primary, secondary))


def draw_round_overlay(
    screen: Canvas, game: CoinGame, paused: bool, age_seconds: float
) -> None:
    """Draw the pause or results panel over the game."""
    _draw_shade(
        screen, round(SHADE_ALPHA * smoothstep(age_seconds / SHADE_FADE_SECONDS))
    )
    panel = PAUSE_PANEL if paused else RESULTS_PANEL
    accent = MINT if paused else GOLD
    angled_panel(screen, panel, PANEL_COLOR, "#6c8cb2", bevel=23)
    top_y = panel.top + 1
    line(screen.surface, accent, (panel.left + 30, top_y), (panel.left + 126, top_y), 2)
    screen.draw.text(
        "Paused" if paused else "Game over",
        center=(CENTER_X, 169 if paused else RESULTS_TITLE_Y),
        fontname=DISPLAY_FONT,
        fontsize=84 if paused else 80,
        color=LIGHT_TEXT,
    )
    if not paused:
        _draw_results(screen, game, age_seconds)


def _counted(value: int, age_seconds: float) -> int:
    progress = (age_seconds - COUNT_UP_DELAY_SECONDS) / COUNT_UP_SECONDS
    return round(value * smoothstep(progress))


def _draw_results(screen: Canvas, game: CoinGame, age_seconds: float) -> None:
    final_bounds = Rect((126, SCORE_BOX_TOP), SCORE_BOX_SIZE)
    best_bounds = Rect((377, SCORE_BOX_TOP), SCORE_BOX_SIZE)
    final_score = _counted(game.scores.score, age_seconds)
    _draw_score_box(screen, final_bounds, ScoreBox("Final score", final_score, GOLD))
    if game.scores.is_new_best:
        best_value = _counted(game.scores.best_score, age_seconds)
        box = ScoreBox("New best!", best_value, MINT, MINT)
        _draw_score_box(screen, best_bounds, box)
        _draw_new_best_burst(screen, best_bounds, age_seconds - NEW_BEST_REVEAL_SECONDS)
    else:
        box = ScoreBox("Best score", game.scores.best_score, LIGHT_TEXT)
        _draw_score_box(screen, best_bounds, box)
    _draw_stats(screen, game, age_seconds)


def _draw_score_box(screen: Canvas, bounds: Rect, box: ScoreBox) -> None:
    angled_panel(screen, bounds, "#172844", "#426185", bevel=12)
    screen.draw.text(
        box.label,
        center=(bounds.centerx, bounds.top + 19),
        fontname=UI_FONT,
        fontsize=20,
        color=box.label_color,
    )
    screen.draw.text(
        str(box.value),
        center=(bounds.centerx, bounds.top + 56),
        fontname=DISPLAY_FONT,
        fontsize=48,
        color=box.value_color,
    )


def _draw_stats(screen: Canvas, game: CoinGame, age_seconds: float) -> None:
    values = (
        game.level,
        game.stats.gold_coins_caught,
        game.stats.perfect_catches,
        game.stats.combo.best_streak,
    )
    stats = zip(STAT_CENTERS_X, RESULT_STATS, values, strict=True)
    for index, (center_x, (icon_name, label), value) in enumerate(stats):
        reveal_age = (
            age_seconds - STAT_REVEAL_START_SECONDS - index * STAT_REVEAL_STEP_SECONDS
        )
        reveal = smoothstep(reveal_age / STAT_FADE_SECONDS)
        if reveal <= 0:
            continue
        lift = round(8 * (1 - reveal))
        icon = _popped_icon(icon_name, reveal_age / STAT_POP_SECONDS, reveal)
        screen.blit_hires_centered(icon, (center_x, STAT_ICON_Y + lift))
        screen.draw.text(
            str(round(value * smoothstep(reveal_age / STAT_COUNT_SECONDS))),
            center=(center_x, STAT_VALUE_Y + lift),
            fontname=DISPLAY_FONT,
            fontsize=30,
            color=LIGHT_TEXT,
            alpha=reveal,
        )
        screen.draw.text(
            label,
            center=(center_x, STAT_LABEL_Y + lift),
            fontname=UI_FONT,
            fontsize=18,
            color=RESULTS_MUTED_TEXT,
            alpha=reveal,
        )


@cache
def _icon_artwork(icon_name: str) -> Surface:
    source = getattr(images, icon_name)
    return source.subsurface(source.get_bounding_rect(min_alpha=24))


@lru_cache(maxsize=64)
def _sized_icon(icon_name: str, pixels: int) -> Surface:
    artwork = _icon_artwork(icon_name)
    scale = pixels / max(artwork.get_size())
    size = tuple(max(1, round(side * scale)) for side in artwork.get_size())
    return smoothscale(artwork, size)


def _popped_icon(icon_name: str, pop_progress: float, opacity: float) -> Surface:
    progress = clamp(pop_progress)
    scale = 0.5 + 0.5 * smoothstep(progress) + 0.18 * sin(pi * progress)
    popped = _sized_icon(icon_name, round(STAT_ICON_SIZE * RENDER_SCALE * scale))
    popped.set_alpha(round(255 * opacity))
    return popped


def _draw_new_best_burst(screen: Canvas, bounds: Rect, burst_age: float) -> None:
    progress = burst_age / BURST_SECONDS
    if not 0 <= progress < 1:
        return
    eased = 1 - (1 - progress) ** 3
    fade_color = Color(PANEL_COLOR)
    grow = round(10 * eased)
    rect(
        screen.surface,
        Color(MINT).lerp(fade_color, progress),
        bounds.inflate(2 * grow, 2 * grow),
        width=2,
        border_radius=6,
    )
    size = max(1, round(3 * (1 - progress)))
    reach = BURST_TRAVEL_PIXELS * eased + 6
    for index in range(BURST_SPARK_COUNT):
        angle = tau * index / BURST_SPARK_COUNT
        x = bounds.centerx + (bounds.width / 2 + reach) * cos(angle)
        y = bounds.centery + (bounds.height / 2 + reach) * sin(angle)
        ink = Color(GOLD if index % 2 else MINT).lerp(fade_color, progress)
        polygon(
            screen.surface,
            ink,
            ((x, y - 2 * size), (x + size, y), (x, y + 2 * size), (x - size, y)),
        )


def draw_transition(screen: Canvas, progress: float) -> None:
    """Fade out before a new round."""
    overlay_alpha = round(170 * clamp(progress) ** 2)
    _draw_shade(screen, overlay_alpha)


def _draw_shade(screen: Canvas, alpha: int) -> None:
    shade = _shade()
    shade.set_alpha(alpha)
    screen.blit(shade, (0, 0))


@cache
def _shade() -> Surface:
    shade = Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
    shade.fill("#070d1e")
    return shade
