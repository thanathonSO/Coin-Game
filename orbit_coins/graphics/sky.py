"""Animated sky that develops as the levels rise."""

from functools import cache
from math import floor, hypot, pi, sin, tau
from random import Random
from typing import NamedTuple

import numpy as np
from pgzero.loaders import images
from pygame import SRCALPHA, Rect, Surface
from pygame.surfarray import array3d, array_alpha, blit_array, pixels_alpha
from pygame.transform import smoothscale

from orbit_coins.config import PLAYFIELD_BOTTOM, WINDOW_WIDTH
from orbit_coins.core.levels import is_rush_level
from orbit_coins.graphics.canvas import Canvas
from orbit_coins.graphics.easing import clamp, smoothstep
from orbit_coins.graphics.surfaces import scaled_to_cover
from orbit_coins.services.display import RENDER_SCALE

SKY_SIZE = (WINDOW_WIDTH, PLAYFIELD_BOTTOM)
PLANET_CENTER = (541, 305)
PLANET_RADIUS = (105, 107)
RING_ROTATION = (0.951, 0.309)
RING_SEMI_AXES = (230, 41)
MOON_ORBIT = (630, 145)
MOON_TRANSIT = (487, 249)
STAR_CENTER = (669, 123)
NEBULA_BOUNDS = Rect(0, 211, 568, 194)
RING_BOUNDS = Rect(328, 179, WINDOW_WIDTH - 328, 226)
SKY_STORY_LEVELS = 12
CYCLE_LEVELS = 3
CYCLE_TINTS = ((70, 140, 190), (150, 80, 190), (190, 120, 60))
RUSH_TINT = (60, 190, 230)
TINT_ALPHA = 30
_EVENT_LEVEL_SPACING = SKY_STORY_LEVELS // 4
MOONRISE_LEVEL = _EVENT_LEVEL_SPACING
NEBULA_LEVEL = 2 * _EVENT_LEVEL_SPACING
TRANSIT_LEVEL = 3 * _EVENT_LEVEL_SPACING
FLARE_LEVEL = 4 * _EVENT_LEVEL_SPACING
STAR_COUNT = 64
STARTING_STAR_COUNT = 28
STAR_LAYER_COUNT = 3
STAR_SPRITE_SIZE = 5
STAR_DRIFT_PIXELS_PER_SECOND = (4.0, 8.0, 13.0)
STAR_LAYER_BRIGHTNESS = (0.5, 0.7, 0.95)
STAR_SOFTNESS = (0.55, 0.7, 0.85)
STAR_WRAP_MARGIN = STAR_SPRITE_SIZE


class Star(NamedTuple):
    """One background star."""

    x: int
    y: int
    layer: int
    unlock_level: int
    twinkle_phase: float


def _star_unlock_level(index: int) -> int:
    if index < STARTING_STAR_COUNT:
        return 1
    late_star_rank = index - STARTING_STAR_COUNT
    late_star_count = STAR_COUNT - STARTING_STAR_COUNT
    return 2 + late_star_rank * (SKY_STORY_LEVELS - 1) // late_star_count


def _scatter_stars() -> tuple[Star, ...]:
    placement = Random(54)
    return tuple(
        Star(
            x=placement.randrange(WINDOW_WIDTH),
            y=placement.randrange(14, PLAYFIELD_BOTTOM - 32),
            layer=index % STAR_LAYER_COUNT,
            unlock_level=_star_unlock_level(index),
            twinkle_phase=placement.uniform(0, tau),
        )
        for index in range(STAR_COUNT)
    )


_STARS = _scatter_stars()


def prepare_sky() -> None:
    """Build the cached art before it is needed."""
    _hires_backdrop()
    _moon_emergence()
    _moon_in_shadow()
    _nebula_frames()
    _ring_light()
    _stellar_bloom()
    for layer in range(STAR_LAYER_COUNT):
        _star_sprite(layer)


def draw_sky(
    screen: Canvas, elapsed_seconds: float, level: int, transition_progress: float
) -> None:
    """Draw the sky for this level and moment."""
    screen.blit_hires(_hires_backdrop(), (0, 0))
    moonrise = _event_progress(level, MOONRISE_LEVEL, transition_progress)
    nebula = _event_progress(level, NEBULA_LEVEL, transition_progress)
    transit = _event_progress(level, TRANSIT_LEVEL, transition_progress)
    flare = _event_progress(level, FLARE_LEVEL, transition_progress)
    _draw_stars(screen, elapsed_seconds, level, transition_progress)
    _draw_nebula(screen, nebula, elapsed_seconds)
    _draw_ring_light(screen, transit)
    _draw_moon(screen, moonrise, transit)
    _draw_stellar_flare(screen, flare, elapsed_seconds)
    _draw_level_tint(screen, level, transition_progress)


def _draw_level_tint(screen: Canvas, level: int, transition_progress: float) -> None:
    previous_tint = _level_tint(level - 1)
    current_tint = _level_tint(level)
    if previous_tint == current_tint:
        if current_tint is not None:
            _blit_tint(screen, current_tint, TINT_ALPHA)
        return
    fade_in = smoothstep(transition_progress)
    if previous_tint is not None:
        _blit_tint(screen, previous_tint, round(TINT_ALPHA * (1 - fade_in)))
    if current_tint is not None:
        _blit_tint(screen, current_tint, round(TINT_ALPHA * fade_in))


def _blit_tint(screen: Canvas, tint: tuple[int, int, int], alpha: int) -> None:
    if alpha:
        overlay = _tint_overlay(tint)
        overlay.set_alpha(alpha)
        screen.blit_hires(overlay, (0, 0))


def _level_tint(level: int) -> tuple[int, int, int] | None:
    if level < 1:
        return None
    if is_rush_level(level):
        return RUSH_TINT
    if level <= SKY_STORY_LEVELS:
        return None
    cycle = (level - SKY_STORY_LEVELS - 1) // CYCLE_LEVELS
    return CYCLE_TINTS[cycle % len(CYCLE_TINTS)]


@cache
def _tint_overlay(tint: tuple[int, int, int]) -> Surface:
    overlay = Surface((SKY_SIZE[0] * RENDER_SCALE, SKY_SIZE[1] * RENDER_SCALE))
    overlay.fill(tint)
    return overlay


def _event_progress(level: int, event_level: int, progress: float) -> float:
    if level < event_level:
        return 0.0
    if level > event_level:
        return 1.0
    return clamp(progress)


def _draw_stars(
    screen: Canvas, elapsed_seconds: float, level: int, transition_progress: float
) -> None:
    for star in _STARS:
        appearance = smoothstep(level - star.unlock_level + transition_progress)
        if appearance <= 0:
            continue
        x = _star_x(star, elapsed_seconds)
        twinkle = 0.8 + 0.2 * sin(elapsed_seconds * 1.4 + star.twinkle_phase)
        brightness = (
            appearance
            * twinkle
            * STAR_LAYER_BRIGHTNESS[star.layer]
            * _backdrop_clearance(x, star.y)
        )
        _blit_star(screen, star, x, brightness)


def _star_x(star: Star, elapsed_seconds: float) -> float:
    drift = elapsed_seconds * STAR_DRIFT_PIXELS_PER_SECOND[star.layer]
    wrap_width = WINDOW_WIDTH + 2 * STAR_WRAP_MARGIN
    return (star.x - drift + STAR_WRAP_MARGIN) % wrap_width - STAR_WRAP_MARGIN


def _blit_star(screen: Canvas, star: Star, x: float, brightness: float) -> None:
    sprite = _star_sprite(star.layer)
    radius = STAR_SPRITE_SIZE // 2
    left_pixel = floor(x)
    right_weight = x - left_pixel
    for pixel_x, weight in (
        (left_pixel, 1 - right_weight),
        (left_pixel + 1, right_weight),
    ):
        alpha = round(255 * brightness * weight)
        if alpha > 0:
            sprite.set_alpha(alpha)
            screen.blit(sprite, (pixel_x - radius, star.y - radius))


def _backdrop_clearance(x: float, y: float) -> float:
    """Fade stars out where the planet or its ring is drawn over the sky."""
    offset_x, offset_y = x - PLANET_CENTER[0], y - PLANET_CENTER[1]
    planet_radius = hypot(offset_x / PLANET_RADIUS[0], offset_y / PLANET_RADIUS[1])
    ring_radius = _ring_radius(offset_x, offset_y)
    return min(
        smoothstep((planet_radius - 1.0) / 0.1),
        smoothstep((ring_radius - 1.1) / 0.2),
    )


def _ring_radius(
    offset_x: np.ndarray | float, offset_y: np.ndarray | float
) -> np.ndarray | float:
    ring_x = RING_ROTATION[0] * offset_x - RING_ROTATION[1] * offset_y
    ring_y = RING_ROTATION[1] * offset_x + RING_ROTATION[0] * offset_y
    return np.hypot(ring_x / RING_SEMI_AXES[0], ring_y / RING_SEMI_AXES[1])


def _draw_nebula(screen: Canvas, progress: float, elapsed_seconds: float) -> None:
    if progress <= 0:
        return
    position = smoothstep((progress - 0.08) / 0.92)
    frames = _nebula_frames()
    intensity = 0.86 + 0.09 * sin(pi * progress) + 0.05 * sin(elapsed_seconds * 1.22)
    _draw_frames(screen, frames, position, intensity)


def _draw_ring_light(screen: Canvas, progress: float) -> None:
    if progress <= 0:
        return
    rise = smoothstep((progress - 0.16) / 0.39)
    settle = 1 - smoothstep((progress - 0.53) / 0.47)
    light = _ring_light()
    light.set_alpha(round((68 + 178 * settle) * rise))
    screen.blit(light, RING_BOUNDS)


def _draw_moon(screen: Canvas, moonrise: float, transit: float) -> None:
    if moonrise <= 0:
        return
    if moonrise < 1:
        position = smoothstep((moonrise - 0.06) / 0.90)
        frames = _moon_emergence()
        moon, bounds = frames[round(position * (len(frames) - 1))]
        screen.blit(moon, bounds)
        return

    path = smoothstep((transit - 0.1) / 0.86)
    center = _curve(MOON_ORBIT, (648, 239), MOON_TRANSIT, path)
    shadow = smoothstep((path - 0.27) / 0.43)
    moon = _moon()
    bounds = moon.get_rect(center=center)
    if shadow < 1:
        screen.blit(moon, bounds)
    if shadow > 0:
        dark_moon = _moon_in_shadow()
        dark_moon.set_alpha(round(255 * shadow))
        screen.blit(dark_moon, bounds)


def _draw_stellar_flare(
    screen: Canvas, progress: float, elapsed_seconds: float
) -> None:
    if progress <= 0:
        return
    arrival = smoothstep((progress - 0.13) / 0.30)
    fade = 1 - smoothstep((progress - 0.46) / 0.54)
    light = 0.36 + 0.53 * fade + 0.061 * sin(elapsed_seconds * 1.23)
    _draw_frames(screen, _stellar_bloom(), arrival * fade, arrival * light)


def _draw_frames(
    screen: Canvas,
    frames: tuple[tuple[Surface, Rect], ...],
    position: float,
    intensity: float,
) -> None:
    frame_index = position * (len(frames) - 1)
    whole = floor(frame_index)
    fraction = frame_index - whole
    for index, weight in ((whole, 1 - fraction), (whole + 1, fraction)):
        alpha = round(255 * intensity * weight)
        if alpha:
            layer, bounds = frames[index]
            layer.set_alpha(alpha)
            screen.blit(layer, bounds)


def _curve(
    start: tuple[int, int],
    control: tuple[int, int],
    end: tuple[int, int],
    progress: float,
) -> tuple[int, int]:
    inverse = 1 - progress
    x = (
        inverse**2 * start[0]
        + 2 * inverse * progress * control[0]
        + progress**2 * end[0]
    )
    y = (
        inverse**2 * start[1]
        + 2 * inverse * progress * control[1]
        + progress**2 * end[1]
    )
    return round(x), round(y)


@cache
def _moon_emergence() -> tuple[tuple[Surface, Rect], ...]:
    source = _moon()
    source_alpha = array_alpha(source).astype(np.float32)
    frames = []
    for progress in np.linspace(0, 1, 151):
        position = _curve((563, 264), (657, 232), MOON_ORBIT, progress)
        bounds = source.get_rect(center=position)
        x, y = _coordinates(bounds)
        distance = np.hypot(
            (x - PLANET_CENTER[0]) / PLANET_RADIUS[0],
            (y - PLANET_CENTER[1]) / PLANET_RADIUS[1],
        )
        visible = np.clip((distance - 0.996) / 0.025, 0, 1)
        sprite = source.copy()
        alpha = pixels_alpha(sprite)
        alpha[:, :] = np.rint(source_alpha * visible).astype(np.uint8)
        del alpha
        frames.append((sprite, bounds))
    return tuple(frames)


@cache
def _moon() -> Surface:
    size = 70
    x = (np.arange(size)[:, None] - size / 2) / 27
    y = (np.arange(size)[None, :] - size / 2) / 27
    distance = np.hypot(x, y)
    depth = np.sqrt(np.clip(1 - distance**2, 0, 1))
    light = np.clip(0.68 * x - 0.49 * y + 0.23 * depth, 0, 1)
    relief = 1 + 0.065 * np.sin(23 * x + 15 * y) * np.sin(17 * y - 9 * x)
    for crater_x, crater_y, radius in (
        (0.43, -0.4, 0.21),
        (-0.06, -0.33, 0.17),
        (0.26, 0.31, 0.14),
    ):
        crater = np.hypot(x - crater_x, y - crater_y)
        relief -= 0.21 * np.exp(-((crater / radius) ** 2))
        relief += 0.13 * np.exp(-(((crater - radius) / 0.044) ** 2))
    color = np.array((9, 14, 31)) + (121 * light * relief)[..., None] * np.array(
        (0.50, 0.73, 1)
    )
    rim = np.exp(-(((distance - 0.955) / 0.060) ** 2)) * light
    color += rim[..., None] * np.array((25, 40, 63))
    opacity = 255 * np.clip((1.014 - distance) * 23, 0, 1)
    return _surface_from_rgba(color, opacity)


@cache
def _moon_in_shadow() -> Surface:
    source = _moon()
    pixels = array3d(source).astype(np.float32) * np.array((0.6, 0.56, 0.73))
    return _surface_from_rgba(pixels, array_alpha(source))


@cache
def _nebula_frames() -> tuple[tuple[Surface, Rect], ...]:
    base, x, y = _art_region(NEBULA_BOUNDS)
    texture = np.clip((_luminance(base) - 8) / 29, 0, 1) ** 0.82
    cloud_height = 339 - 22 * np.sin(x / 163) + 6 * np.sin(x / 41)
    shape = np.exp(-0.5 * ((y - cloud_height) / 54) ** 2)
    edge_fade = np.clip((NEBULA_BOUNDS.right - x) / 99, 0, 1)
    edge_fade = edge_fade * np.clip((y - NEBULA_BOUNDS.top) / 54, 0, 1)
    edge_fade *= np.clip((NEBULA_BOUNDS.bottom - y) / 38, 0, 1)
    tint = np.array((89, 112, 198)) + (x / NEBULA_BOUNDS.width)[..., None] * np.array(
        (-16, 27, 14)
    )
    color = base * 1.18 + tint
    strength = 179 * texture * shape * edge_fade
    frames = []
    for front in np.linspace(NEBULA_BOUNDS.right + 115, -115, 22):
        reveal = np.clip((x - front + 95) / 180, 0, 1)
        reveal = reveal**2 * (3 - 2 * reveal)
        frames.append((_surface_from_rgba(color, strength * reveal), NEBULA_BOUNDS))
    return tuple(frames)


@cache
def _ring_light() -> Surface:
    base, x, y = _art_region(RING_BOUNDS)
    rel_x, rel_y = x - PLANET_CENTER[0], y - PLANET_CENTER[1]
    radius = _ring_radius(rel_x, rel_y)
    shape = np.exp(-0.5 * ((radius - 0.92) / 0.233) ** 2)
    texture = np.clip((_luminance(base) - 10) / 58, 0, 1)
    edge_fade = np.clip((RING_BOUNDS.bottom - y) / 40, 0, 1)
    opacity = 132 * shape * texture * edge_fade
    return _surface_from_rgba(base * 1.08 + np.array((90, 123, 192)), opacity)


@cache
def _stellar_light() -> Surface:
    size = 104
    x, y = _coordinates(Rect(-size // 2, -size // 2, size, size))
    distance = np.hypot(x, y)
    core = np.exp(-0.5 * (distance / 2.7) ** 2)
    inner = np.exp(-0.5 * (distance / 10.0) ** 2)
    halo = np.exp(-0.5 * (distance / 19.0) ** 2)
    angle = 0.25
    along = x * np.cos(angle) - y * np.sin(angle)
    across = x * np.sin(angle) + y * np.cos(angle)
    rays = np.exp(-np.abs(along) / 17 - np.abs(across) / 0.92)
    rays += 0.57 * np.exp(-np.abs(across) / 11 - np.abs(along) / 0.88)
    opacity = 190 * core + 54 * inner + 31 * halo + 108 * rays
    tint = np.array((108, 148, 239)) + core[..., None] * np.array((147, 107, 16))
    rim_fade = np.clip((49 - distance) / 10, 0, 1)
    return _surface_from_rgba(tint, opacity * rim_fade)


@cache
def _stellar_bloom() -> tuple[tuple[Surface, Rect], ...]:
    source = _stellar_light()
    frames = []
    for scale in np.linspace(0.72, 1.58, 21):
        size = (round(source.get_width() * scale), round(source.get_height() * scale))
        frame = smoothscale(source, size)
        frames.append((frame, frame.get_rect(center=STAR_CENTER)))
    return tuple(frames)


@cache
def _backdrop() -> Surface:
    return _cover_artwork(1)


@cache
def _hires_backdrop() -> Surface:
    return _cover_artwork(RENDER_SCALE)


def _cover_artwork(scale: int) -> Surface:
    artwork = images.playfield_backdrop
    bounds = Rect(0, 0, SKY_SIZE[0] * scale, SKY_SIZE[1] * scale)
    cover = scaled_to_cover(artwork, bounds.size)
    backdrop = Surface(bounds.size).convert()
    backdrop.blit(cover, cover.get_rect(center=bounds.center))
    return backdrop


def _art_region(bounds: Rect) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    x, y = _coordinates(bounds)
    return array3d(_backdrop().subsurface(bounds)).astype(np.float32), x, y


def _coordinates(bounds: Rect) -> tuple[np.ndarray, np.ndarray]:
    return np.arange(bounds.left, bounds.right)[:, None], np.arange(
        bounds.top, bounds.bottom
    )[None, :]


def _luminance(pixels: np.ndarray) -> np.ndarray:
    return pixels @ np.array((0.22, 0.69, 0.09), dtype=np.float32)


def _surface_from_rgba(rgb: np.ndarray, opacity: np.ndarray) -> Surface:
    layer = Surface(opacity.shape, SRCALPHA)
    blit_array(layer, np.clip(np.rint(rgb), 0, 255).astype(np.uint8))
    alpha = pixels_alpha(layer)
    alpha[:, :] = np.clip(np.rint(opacity), 0, 255).astype(np.uint8)
    del alpha
    return layer


@cache
def _star_sprite(layer: int) -> Surface:
    radius = STAR_SPRITE_SIZE // 2
    x, y = _coordinates(Rect(-radius, -radius, STAR_SPRITE_SIZE, STAR_SPRITE_SIZE))
    softness = STAR_SOFTNESS[layer]
    opacity = np.exp(-(x**2 + y**2) / (2 * softness**2))
    if layer == STAR_LAYER_COUNT - 1:
        spike = np.exp(-(np.minimum(abs(x), abs(y)) ** 2) / 0.25) * np.exp(
            -(np.maximum(abs(x), abs(y)) ** 2) / 2.9
        )
        opacity = np.maximum(opacity, 0.4 * spike)
    color = np.broadcast_to(
        (150 + layer * 12, 178 + layer * 12, 232), (*opacity.shape, 3)
    )
    return _surface_from_rgba(color, 255 * opacity)
