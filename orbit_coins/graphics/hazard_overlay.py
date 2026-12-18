"""Hazard warnings, screen effects and timers."""

from functools import cache
from math import cos, pi, sin

import numpy as np
from pygame import SRCALPHA, Color, Rect, Surface
from pygame.surfarray import pixels_alpha
from pygame.transform import smoothscale

from orbit_coins.config import CENTER_X, PLAYFIELD_BOTTOM, WINDOW_WIDTH
from orbit_coins.core.game import CoinGame
from orbit_coins.core.hazards import HazardKind
from orbit_coins.graphics.canvas import Canvas
from orbit_coins.graphics.drops import glow
from orbit_coins.graphics.easing import smoothstep
from orbit_coins.graphics.event_icons import EventIcon, draw_icon_label
from orbit_coins.graphics.palette import LIGHT_TEXT, TEXT_OUTLINE
from orbit_coins.graphics.widgets import BannerLine, draw_banner_line, draw_meter
from orbit_coins.services.typography import DISPLAY_FONT

HAZARD_COLORS = {HazardKind.STORM: "#ff7f86", HazardKind.SWEEP: "#ffb36b"}
HAZARD_ICONS = {HazardKind.STORM: EventIcon.STORM, HazardKind.SWEEP: EventIcon.SWEEP}
EDGE_TINTS = {HazardKind.STORM: (255, 60, 70), HazardKind.SWEEP: (255, 150, 60)}
EDGE_ALPHA = 85
FLARE_PERIOD_SECONDS = 3.2
FLARE_PEAK_ALPHA = 46
FLARE_COLOR = (255, 150, 90)
SWEEP_WAKE_SECONDS = 0.85


def draw_timed_meter(
    screen: Canvas,
    label: str,
    share: float,
    color: Color | str,
    top: int,
    *,
    icon: EventIcon,
) -> None:
    """Draw a titled bar that runs out."""
    draw_icon_label(
        screen,
        icon,
        label,
        (CENTER_X, top),
        24,
        fontname=DISPLAY_FONT,
        fontsize=26,
        color=color,
        owidth=1.2,
        ocolor=TEXT_OUTLINE,
    )
    track = Rect(CENTER_X - 80, top + 18, 160, 6)
    draw_meter(screen.surface, track, share, color)


def draw_hazard_meter(screen: Canvas, game: CoinGame, top: int) -> None:
    """Show the time left in the active hazard."""
    hazard = game.hazard
    if not hazard.is_active:
        return
    share = hazard.seconds_left / hazard.spec.active_seconds
    label = hazard.spec.title.rstrip("!")
    draw_timed_meter(
        screen,
        label,
        share,
        HAZARD_COLORS[hazard.kind],
        top,
        icon=HAZARD_ICONS[hazard.kind],
    )


def draw_hazard_backdrop(
    screen: Canvas, game: CoinGame, visual_time: float, *, edge_visibility: float = 1.0
) -> None:
    """Tint the sky while a hazard is coming or running."""
    hazard = game.hazard
    if game.is_game_over or not (hazard.is_warning or hazard.is_active):
        return
    if hazard.is_warning:
        intensity = 0.55 + 0.45 * sin(visual_time * 12)
    else:
        intensity = (0.4 + 0.15 * sin(visual_time * 5)) * edge_visibility
    if alpha := round(255 * max(0.0, intensity)):
        overlay = _edge_overlay(EDGE_TINTS[hazard.kind])
        overlay.set_alpha(alpha)
        screen.blit(overlay, (0, 0))
    if hazard.is_active and hazard.kind is HazardKind.STORM and edge_visibility > 0:
        _draw_solar_flare(screen, visual_time, edge_visibility)
    if hazard.kind is HazardKind.SWEEP:
        _draw_sweep_wake(screen, game, edge_visibility)


def draw_hazard_warning(screen: Canvas, game: CoinGame) -> None:
    """Announce the hazard that is about to start."""
    hazard = game.hazard
    progress = hazard.progress
    arrival = smoothstep(progress / 0.2)
    pulse = 0.88 + 0.12 * sin(progress * 36)
    draw_banner_line(
        screen,
        BannerLine(hazard.spec.title, 120, 50, HAZARD_COLORS[hazard.kind], 1.4),
        arrival,
        arrival * pulse,
        icon=HAZARD_ICONS[hazard.kind],
    )
    draw_banner_line(
        screen, BannerLine(hazard.spec.hint, 166, 24, LIGHT_TEXT, 1.2), arrival, arrival
    )


def _draw_sweep_wake(screen: Canvas, game: CoinGame, strength: float) -> None:
    wave = game.hazard.latest_wave
    if wave is None or wave.age_seconds >= SWEEP_WAKE_SECONDS:
        return
    progress = wave.age_seconds / SWEEP_WAKE_SECONDS
    progress_x = 1 - progress if wave.direction < 0 else progress
    glow_strip = _sweep_wake()
    glow_strip.set_alpha(round(210 * sin(pi * progress) * strength))
    left = progress_x * (WINDOW_WIDTH + glow_strip.get_width()) - glow_strip.get_width()
    screen.blit(glow_strip, (round(left), 16))


@cache
def _sweep_wake() -> Surface:
    return smoothscale(glow(26, (255, 120, 73), 56), (260, 52))


def _draw_solar_flare(screen: Canvas, visual_time: float, strength: float) -> None:
    """A slow warm swell from the top edge, like a flare washing past the ship."""
    swell = 0.5 - 0.5 * cos(visual_time * 2 * pi / FLARE_PERIOD_SECONDS)
    glow_overlay = _flare_overlay()
    glow_overlay.set_alpha(round(FLARE_PEAK_ALPHA * swell * strength))
    screen.blit(glow_overlay, (0, 0))


@cache
def _flare_overlay() -> Surface:
    fade = np.linspace(1, 0, PLAYFIELD_BOTTOM)[None, :] ** 2
    overlay = Surface((WINDOW_WIDTH, PLAYFIELD_BOTTOM), SRCALPHA)
    overlay.fill(FLARE_COLOR)
    pixels_alpha(overlay)[:] = (np.repeat(fade, WINDOW_WIDTH, axis=0) * 255).astype(
        np.uint8
    )
    return overlay


@cache
def _edge_overlay(tint: tuple[int, int, int]) -> Surface:
    width, height = WINDOW_WIDTH, PLAYFIELD_BOTTOM
    x = np.linspace(-1, 1, width)[:, None]
    y = np.linspace(-1, 1, height)[None, :]
    edge = np.clip((np.sqrt(x**2 * 0.9 + y**2) - 0.55) / 0.55, 0, 1) ** 2
    overlay = Surface((width, height), SRCALPHA)
    overlay.fill(tint)
    pixels_alpha(overlay)[:] = (edge * EDGE_ALPHA).astype(np.uint8)
    return overlay
