"""Falling coins with their trails and halos."""

from functools import cache, lru_cache
from math import pi, sin
from typing import NamedTuple

from pygame import SRCALPHA, Color, Rect, Surface
from pygame.transform import smoothscale

from orbit_coins.core.coin import FallingCoin
from orbit_coins.graphics.canvas import Canvas
from orbit_coins.graphics.shapes import ellipse, line, polygon
from orbit_coins.services.display import RENDER_SCALE

EMBER_COLOR = Color("#db7754")
EMBER_FADE = Color("#281b31")


class DropStyle(NamedTuple):
    """Appearance of one falling object."""

    sprite: Surface
    tint: tuple[int, int, int]
    spin_phase: float
    spins: bool = True


def draw_drop(
    screen: Canvas,
    coin: FallingCoin,
    style: DropStyle,
    visual_time: float,
    frame_blend: float,
) -> None:
    """Draw a released coin between its last two positions."""
    if not coin.is_released:
        return

    sprite, tint, spin_phase, spins = style
    coin_x = round(coin.previous_x + (coin.actor.x - coin.previous_x) * frame_blend)
    coin_y = round(coin.previous_y + (coin.actor.y - coin.previous_y) * frame_blend)
    half_height = sprite.get_height() // RENDER_SCALE // 2
    if coin_y + half_height <= 0:
        return

    if coin_y >= half_height:
        if coin.horizontal_drift:
            _draw_comet_tail(screen, coin_x, coin_y, coin, visual_time)
        else:
            _draw_trail(screen, coin_x, coin_y, coin.vertical_speed, tint)
        halo = glow(27, tint)
        halo.set_alpha(round(255 * min(1.0, (coin_y - half_height) / 22)))
        screen.blit(halo, (coin_x - 27, coin_y - 27))

    coin_face = sprite
    if spins and not coin.horizontal_drift:
        spin = 0.84 + 0.16 * sin(visual_time * 8 + spin_phase)
        coin_face = _coin_face(sprite, round(sprite.get_width() * spin))
    screen.blit_hires_centered(coin_face, (coin_x, coin_y))


@lru_cache(maxsize=160)
def _coin_face(sprite: Surface, width: int) -> Surface:
    return smoothscale(sprite, (width, sprite.get_height()))


def _draw_comet_tail(
    screen: Canvas, x: int, y: int, coin: FallingCoin, visual_time: float
) -> None:
    length = min(62, round(coin.vertical_speed * 0.10))
    if length < 12:
        return
    lean = round(length * (0.32 if coin.horizontal_drift > 0 else -0.32))
    for width, reach, color in (
        (13, 1.0, "#68322d"),
        (9, 0.78, "#b9522e"),
        (5, 0.51, "#f48350"),
    ):
        tip = (x - lean * reach, y - length * reach)
        polygon(screen.surface, color, ((x - width, y - 3), tip, (x + width, y - 6)))
    for side in (-1, 1):
        phase = (visual_time * 2 + coin.landing_x * 0.013 + 0.25 * side) % 1
        reach = 0.52 + 0.56 * phase
        ember_x = x - lean * reach + side * (6 + 5 * phase)
        ember_y = y - length * reach
        color = EMBER_FADE.lerp(EMBER_COLOR, sin(phase * pi) * 0.75)
        line(
            screen.surface,
            color,
            (ember_x, ember_y),
            (ember_x - lean * 0.08, ember_y - 4),
        )


def _draw_trail(
    screen: Canvas, coin_x: int, coin_y: int, speed: float, tint: tuple[int, int, int]
) -> None:
    speed_factor = min(1, speed / 440)
    for trail_index in range(1, 4):
        trail_height = round((15 + 7 * trail_index) * speed_factor)
        if trail_height > 6:
            trail_x = coin_x + (trail_index - 2) * 7
            tail_y = coin_y - 13 - trail_index * 3
            trail_color = tuple(
                round(channel * (0.54 - 0.1 * trail_index)) for channel in tint
            )
            line(
                screen.surface,
                trail_color,
                (trail_x, tail_y - trail_height),
                (trail_x, tail_y),
            )


@cache
def glow(radius: int, tint: tuple[int, int, int], peak_alpha: int = 68) -> Surface:
    """Round halo that fades toward its edge."""
    halo = Surface((radius * 2, radius * 2), SRCALPHA)
    for inset in range(radius, 0, -1):
        alpha = round(peak_alpha * (1 - inset / radius) ** 1.5)
        bounds = Rect(radius - inset, radius - inset, inset * 2, inset * 2)
        ellipse(halo, (*tint, alpha), bounds)
    return halo
