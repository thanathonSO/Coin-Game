"""Hazard warnings, screen effects and timers."""

from functools import cache
from math import cos, pi, sin

import numpy as np
from pgzero.screen import Screen
from pygame import SRCALPHA, Color, Rect, Surface
from pygame.draw import polygon
from pygame.surfarray import pixels_alpha

from orbit_coins.config import CENTER_X, DECK_TOP, PLAYFIELD_BOTTOM, WINDOW_WIDTH
from orbit_coins.core.game import CoinGame
from orbit_coins.core.hazards import HazardKind
from orbit_coins.core.spawner import GAP_MARKER_SECONDS
from orbit_coins.graphics.drops import glow
from orbit_coins.graphics.easing import smoothstep
from orbit_coins.graphics.palette import LIGHT_TEXT, TEXT_OUTLINE
from orbit_coins.graphics.widgets import BannerLine, draw_banner_line, draw_meter
from orbit_coins.services.typography import DISPLAY_FONT

SAFE_COLOR = (156, 245, 211)
HAZARD_COLORS = {HazardKind.STORM: "#ff7f86", HazardKind.SWEEP: "#ffb36b"}
EDGE_TINTS = {HazardKind.STORM: (255, 60, 70), HazardKind.SWEEP: (255, 150, 60)}
EDGE_ALPHA = 85
FLARE_PERIOD_SECONDS = 3.2
FLARE_PEAK_ALPHA = 46
FLARE_COLOR = (255, 150, 90)
MARKER_FADE_COLOR = "#10182d"


def draw_timed_meter(
    screen: Screen, label: str, share: float, color: Color | str, top: int
) -> None:
    """Draw a titled bar that runs out."""
    screen.draw.text(
        label,
        center=(CENTER_X, top),
        fontname=DISPLAY_FONT,
        fontsize=26,
        color=color,
        owidth=1.2,
        ocolor=TEXT_OUTLINE,
    )
    track = Rect(CENTER_X - 80, top + 18, 160, 6)
    draw_meter(screen.surface, track, share, color)


def draw_hazard_meter(screen: Screen, game: CoinGame, top: int) -> None:
    """Show the time left in the active hazard."""
    hazard = game.hazard
    if not hazard.is_active:
        return
    share = hazard.seconds_left / hazard.spec.active_seconds
    label = hazard.spec.title.rstrip("!")
    draw_timed_meter(screen, label, share, HAZARD_COLORS[hazard.kind], top)


def draw_hazard_backdrop(screen: Screen, game: CoinGame, visual_time: float) -> None:
    """Tint the sky while a hazard is coming or running."""
    hazard = game.hazard
    if game.is_game_over or not (hazard.is_warning or hazard.is_active):
        return
    if hazard.is_warning:
        intensity = 0.55 + 0.45 * sin(visual_time * 12)
    else:
        intensity = 0.4 + 0.15 * sin(visual_time * 5)
    overlay = _edge_overlay(EDGE_TINTS[hazard.kind])
    overlay.set_alpha(round(255 * max(0.0, intensity)))
    screen.blit(overlay, (0, 0))
    if hazard.is_active and hazard.kind is HazardKind.STORM:
        _draw_solar_flare(screen, visual_time)


def draw_hazard_warning(screen: Screen, game: CoinGame) -> None:
    """Announce the hazard that is about to start."""
    hazard = game.hazard
    progress = hazard.progress
    arrival = smoothstep(progress / 0.2)
    pulse = 0.75 + 0.25 * sin(progress * 36)
    draw_banner_line(
        screen,
        BannerLine(hazard.spec.title, 100, 50, HAZARD_COLORS[hazard.kind], 1.4),
        arrival,
        arrival * pulse,
    )
    draw_banner_line(
        screen, BannerLine(hazard.spec.hint, 146, 24, LIGHT_TEXT, 1.2), arrival, arrival
    )


def draw_gap_marker(screen: Screen, game: CoinGame, visual_time: float) -> None:
    """Point at the safe lane of the nearest incoming sweep wave."""
    hazard = game.hazard
    gap = hazard.next_gap
    if gap is None or hazard.kind is not HazardKind.SWEEP or game.is_game_over:
        return
    fade_in = smoothstep(gap.age_seconds / 0.2)
    fade_out = 1 - smoothstep((gap.age_seconds - 1.3) / (GAP_MARKER_SECONDS - 1.3))
    strength = fade_in * fade_out * (0.75 + 0.25 * sin(visual_time * 14))
    halo = glow(30, SAFE_COLOR, 90)
    halo.set_alpha(round(255 * strength))
    screen.blit(halo, (gap.lane_x - 30, DECK_TOP - 44))
    color = Color(*SAFE_COLOR).lerp(MARKER_FADE_COLOR, 1 - strength)
    tip_y = DECK_TOP - 6
    polygon(
        screen.surface,
        color,
        (
            (gap.lane_x - 9, tip_y - 12),
            (gap.lane_x + 9, tip_y - 12),
            (gap.lane_x, tip_y),
        ),
    )


def _draw_solar_flare(screen: Screen, visual_time: float) -> None:
    """A slow warm swell from the top edge, like a flare washing past the ship."""
    swell = 0.5 - 0.5 * cos(visual_time * 2 * pi / FLARE_PERIOD_SECONDS)
    glow_overlay = _flare_overlay()
    glow_overlay.set_alpha(round(FLARE_PEAK_ALPHA * swell))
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
