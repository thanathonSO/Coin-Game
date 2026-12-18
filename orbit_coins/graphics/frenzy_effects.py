"""Rainbow feedback and a soft playfield edge for Frenzy."""

from functools import cache, lru_cache
from math import sin

import numpy as np
from pgzero import ptext
from pygame import BLEND_ALPHA_SDL2, BLEND_RGBA_MULT, SRCALPHA, Rect, Surface
from pygame.surfarray import pixels_alpha, pixels3d
from pygame.transform import scale, smoothscale

from orbit_coins.config import PLAYFIELD_BOTTOM, WINDOW_WIDTH
from orbit_coins.core.game import FRENZY_SECONDS
from orbit_coins.graphics.canvas import Canvas
from orbit_coins.graphics.easing import smoothstep
from orbit_coins.graphics.palette import TEXT_OUTLINE
from orbit_coins.services.display import RENDER_SCALE
from orbit_coins.services.typography import DISPLAY_FONT

RAINBOW_COLORS = (
    (255, 139, 154),
    (255, 211, 124),
    (167, 255, 158),
    (119, 235, 255),
    (179, 166, 255),
    (255, 153, 222),
)
EDGE_WIDTH = 46
EDGE_PEAK_ALPHA = 54


def prepare_frenzy_effects() -> None:
    """Cache the narrow edge strips before a player catches the rainbow coin."""
    _edge_strips()


@lru_cache(maxsize=96)
def rainbow_label(text: str, fontsize: int) -> Surface:
    """Tint the letters across the entire spectrum while retaining the outline."""
    label = ptext.getsurf(
        text,
        fontname=DISPLAY_FONT,
        fontsize=fontsize * RENDER_SCALE,
        color="white",
        ocolor=TEXT_OUTLINE,
        owidth=1,
    ).copy()
    width, height = label.get_size()
    strip = Surface((width, 1))
    pixels3d(strip)[:, 0] = _rainbow_gradient(np.linspace(0, 1, width))
    label.blit(scale(strip, (width, height)), (0, 0), special_flags=BLEND_RGBA_MULT)
    return label


def frenzy_edge_strength(seconds_left: float) -> float:
    if seconds_left <= 0:
        return 0.0
    fade_in = smoothstep((FRENZY_SECONDS - seconds_left) / 0.32)
    fade_out = smoothstep(seconds_left / 0.6)
    return fade_in * fade_out


def draw_frenzy_edge(screen: Canvas, strength: float, visual_time: float) -> None:
    """Let color drift in around the edges while the center stays clear."""
    swell = 0.88 + 0.12 * sin(visual_time * 2.4)
    alpha = round(255 * strength * swell)
    if not alpha:
        return
    for strip, position in _edge_strips():
        strip.set_alpha(alpha)
        screen.surface.blit(strip, position, special_flags=BLEND_ALPHA_SDL2)


@cache
def _edge_strips() -> tuple[tuple[Surface, tuple[int, int]], ...]:
    width, height = WINDOW_WIDTH, PLAYFIELD_BOTTOM
    x = np.arange(width)[:, None]
    y = np.arange(height)[None, :]
    distance = np.minimum(np.minimum(x, width - 1 - x), np.minimum(y, height - 1 - y))
    overlay = Surface((width, height), SRCALPHA)
    pixels3d(overlay)[:] = _rainbow_gradient((x / width * 0.8 + y / height * 0.4) % 1)
    pixels_alpha(overlay)[:] = (
        EDGE_PEAK_ALPHA * np.clip(1 - distance / EDGE_WIDTH, 0, 1) ** 2
    ).astype(np.uint8)
    middle_height = height - 2 * EDGE_WIDTH
    edges = (
        Rect(0, 0, width, EDGE_WIDTH),
        Rect(0, height - EDGE_WIDTH, width, EDGE_WIDTH),
        Rect(0, EDGE_WIDTH, EDGE_WIDTH, middle_height),
        Rect(width - EDGE_WIDTH, EDGE_WIDTH, EDGE_WIDTH, middle_height),
    )
    return tuple(
        (
            smoothscale(
                overlay.subsurface(edge), (edge.w * RENDER_SCALE, edge.h * RENDER_SCALE)
            ),
            (edge.x * RENDER_SCALE, edge.y * RENDER_SCALE),
        )
        for edge in edges
    )


def _rainbow_gradient(phase: np.ndarray) -> np.ndarray:
    stops = np.linspace(0, 1, len(RAINBOW_COLORS))
    return np.stack(
        [
            np.interp(phase, stops, channel)
            for channel in zip(*RAINBOW_COLORS, strict=True)
        ],
        axis=-1,
    ).astype(np.uint8)
