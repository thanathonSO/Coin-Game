"""Rainbow feedback and a soft playfield edge for Frenzy."""

from functools import cache, lru_cache
from math import sin, tau

import numpy as np
from pgzero import ptext
from pygame import BLEND_ALPHA_SDL2, BLEND_RGBA_MULT, SRCALPHA, Rect, Surface
from pygame.draw import arc
from pygame.surfarray import pixels_alpha, pixels3d
from pygame.transform import scale, smoothscale

from orbit_coins.config import PLAYFIELD_BOTTOM, WINDOW_WIDTH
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
BURST_SECONDS = 0.46
BURST_FRAME_COUNT = 18
BURST_SIZE = 200
RAINBOW_FLOW_SPEED = 46


def prepare_frenzy_effects() -> None:
    """Prepare the burst and edge glow before the rainbow coin appears."""
    _edge_strips()
    _burst_frames()


def draw_frenzy_burst(
    screen: Canvas, center: tuple[float, float], age_seconds: float
) -> None:
    if 0 <= age_seconds < BURST_SECONDS:
        frame = int(age_seconds / BURST_SECONDS * BURST_FRAME_COUNT)
        screen.blit_hires_centered(_burst_frames()[frame], center)


@cache
def _burst_frames() -> tuple[Surface, ...]:
    diameter = BURST_SIZE * RENDER_SCALE
    frames = []
    for index in range(BURST_FRAME_COUNT):
        progress = (index + 1) / BURST_FRAME_COUNT
        expansion = 1 - (1 - progress) ** 2
        alpha = round(224 * (1 - progress**1.4))
        surface = Surface((diameter, diameter), SRCALPHA)
        radius = round((13 + 77 * expansion) * RENDER_SCALE)
        ring = Rect(0, 0, radius * 2, radius * 2)
        ring.center = surface.get_rect().center
        for color_index, color in enumerate(RAINBOW_COLORS):
            start = tau * (color_index / len(RAINBOW_COLORS) + progress * 0.10)
            stop = start + tau * 0.128
            arc(surface, (*color, alpha // 4), ring, start, stop, 5 * RENDER_SCALE)
            arc(surface, (*color, alpha), ring, start, stop, 2 * RENDER_SCALE)
        frames.append(surface)
    return tuple(frames)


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


def draw_rainbow_meter(
    screen: Canvas, track: Rect, share: float, visual_time: float
) -> None:
    """Fill a bar with a rainbow that flows along it."""
    filled_width = round(track.width * share) * RENDER_SCALE
    if filled_width <= 0:
        return
    strip = _flowing_strip(track.width, track.height)
    offset = round(visual_time * RAINBOW_FLOW_SPEED * RENDER_SCALE) % (
        track.width * RENDER_SCALE
    )
    visible = strip.subsurface((offset, 0, filled_width, strip.get_height()))
    screen.blit_hires(visible, track.topleft)


@lru_cache(maxsize=4)
def _flowing_strip(width: int, height: int) -> Surface:
    """Two rainbow cycles side by side so any window of one width loops."""
    pixel_width = width * RENDER_SCALE
    strip = Surface((2 * pixel_width, 1))
    phase = np.arange(2 * pixel_width) / pixel_width % 1
    pixels3d(strip)[:, 0] = _rainbow_gradient(phase)
    return scale(strip, (2 * pixel_width, height * RENDER_SCALE))


def frenzy_edge_strength(seconds_left: float, age_seconds: float) -> float:
    if seconds_left <= 0:
        return 0.0
    fade_in = smoothstep((age_seconds - 0.11) / 0.42)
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
