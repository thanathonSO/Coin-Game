"""Falling coins with their trails and halos."""

from functools import cache
from math import sin
from typing import NamedTuple

from pgzero.screen import Screen
from pygame import SRCALPHA, Rect, Surface
from pygame.draw import ellipse, line
from pygame.transform import smoothscale

from orbit_coins.core.coin import FallingCoin


class DropStyle(NamedTuple):
    """Appearance of one falling object."""

    sprite: Surface
    tint: tuple[int, int, int]
    spin_phase: float


def draw_drop(
    screen: Screen,
    coin: FallingCoin,
    style: DropStyle,
    visual_time: float,
    frame_blend: float,
) -> None:
    """Draw a released coin between its last two positions."""
    if not coin.is_released:
        return

    sprite, tint, spin_phase = style
    coin_x = round(coin.actor.x)
    coin_y = round(coin.previous_y + (coin.actor.y - coin.previous_y) * frame_blend)
    half_height = sprite.get_height() // 2
    if coin_y + half_height <= 0:
        return

    if coin_y >= half_height:
        _draw_trail(screen, coin_x, coin_y, coin.vertical_speed, tint)
        halo = glow(27, tint)
        halo.set_alpha(round(255 * min(1.0, (coin_y - half_height) / 22)))
        screen.blit(halo, (coin_x - 27, coin_y - 27))

    spin = 0.84 + 0.16 * sin(visual_time * 8 + spin_phase)
    coin_face = smoothscale(
        sprite, (round(sprite.get_width() * spin), sprite.get_height())
    )
    screen.blit(coin_face, coin_face.get_rect(center=(coin_x, coin_y)).topleft)


def _draw_trail(
    screen: Screen, coin_x: int, coin_y: int, speed: float, tint: tuple[int, int, int]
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
