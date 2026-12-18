"""Animation of the ship breaking apart."""

from functools import cache
from math import cos, sin, tau

from pygame import Color, Rect, Surface
from pygame.transform import rotozoom

from orbit_coins.config import COIN_LANDING_Y
from orbit_coins.core.game import (
    SHIP_BREAKUP_DELAY_SECONDS,
    SHIP_BREAKUP_DURATION_SECONDS,
)
from orbit_coins.graphics.art import art
from orbit_coins.graphics.canvas import Canvas
from orbit_coins.graphics.drops import glow
from orbit_coins.graphics.easing import smoothstep
from orbit_coins.graphics.shapes import ellipse, line
from orbit_coins.services.display import RENDER_SCALE

_FRAGMENT_MOTION = (
    (-118, -132, -240),
    (-31, -181, 230),
    (108, -147, 265),
    (-143, -91, 310),
    (31, -134, -280),
    (145, -114, -290),
    (-83, -78, -225),
    (13, -87, 275),
    (77, -63, 222),
)
_AMBER = (255, 151, 58)
_MINT = (92, 235, 186)


def prepare_ship_breakup() -> None:
    """Build the cached art before it is needed."""
    _ship_fragments()
    glow(38, _MINT)
    glow(72, _AMBER)


def draw_ship_breakup(
    screen: Canvas, center: tuple[int, int], age_seconds: float
) -> None:
    """Draw the breakup at this point in time."""
    elapsed = age_seconds - SHIP_BREAKUP_DELAY_SECONDS
    if elapsed < 0:
        charge = smoothstep(age_seconds / SHIP_BREAKUP_DELAY_SECONDS)
        _draw_glow(screen, center, 38, _MINT, charge)
        return
    if elapsed >= SHIP_BREAKUP_DURATION_SECONDS:
        return

    _draw_glow(screen, center, 72, _AMBER, 1 - smoothstep(elapsed / 0.35))
    _draw_shockwave(screen, center, elapsed)
    _draw_fragments(screen, center, elapsed)
    _draw_sparks(screen, center, elapsed)


def _draw_glow(
    screen: Canvas,
    center: tuple[int, int],
    radius: int,
    tint: tuple[int, int, int],
    strength: float,
) -> None:
    if strength > 0:
        light = glow(radius, tint)
        light.set_alpha(round(255 * strength))
        screen.blit(light, light.get_rect(center=center).topleft)


def _draw_shockwave(screen: Canvas, center: tuple[int, int], elapsed: float) -> None:
    if elapsed >= 0.44:
        return
    travel = smoothstep(elapsed / 0.44)
    radius = round(21 + 81 * travel)
    height = round(radius * 1.06)
    bounds = Rect(0, 0, radius * 2, height)
    bounds.center = center
    color = Color("#fff0b3").lerp(Color("#212744"), travel)
    ellipse(screen.surface, color, bounds, width=2 if travel < 0.6 else 1)


@cache
def _ship_fragments() -> tuple[tuple[Surface, int, int], ...]:
    ship = art("alien")
    width, height = ship.get_size()
    pieces = []
    for row in range(3):
        for column in range(3):
            left, right = column * width // 3, (column + 1) * width // 3
            top, bottom = row * height // 3, (row + 1) * height // 3
            section = Rect(left, top, right - left, bottom - top)
            pieces.append(
                (
                    ship.subsurface(section).copy(),
                    (section.centerx - width // 2) / RENDER_SCALE,
                    (section.centery - height // 2) / RENDER_SCALE,
                )
            )
    return tuple(pieces)


def _draw_fragments(screen: Canvas, center: tuple[int, int], elapsed: float) -> None:
    fade = 1 - smoothstep((elapsed - 0.32) / 0.68)
    for (fragment, offset_x, offset_y), (speed_x, speed_y, rotation) in zip(
        _ship_fragments(), _FRAGMENT_MOTION, strict=True
    ):
        x = round(center[0] + offset_x + speed_x * elapsed)
        y = round(center[1] + offset_y + speed_y * elapsed + 221 * elapsed**2)
        if y < COIN_LANDING_Y:
            piece = rotozoom(fragment, rotation * elapsed, 1 - 0.18 * elapsed)
            piece.set_alpha(round(255 * fade))
            screen.blit_hires_centered(piece, (x, y))


def _draw_sparks(screen: Canvas, center: tuple[int, int], elapsed: float) -> None:
    fade = smoothstep(elapsed / 0.59)
    if fade >= 1:
        return
    for index in range(19):
        angle = (index + 0.35 * (index % 3)) * tau / 19
        speed = 149 + (index % 5) * 32
        direction_x, direction_y = cos(angle), sin(angle)
        distance = 8 + speed * elapsed * (1 - 0.55 * elapsed)
        x = round(center[0] + direction_x * distance)
        y = round(center[1] + direction_y * distance * 0.75 + 64 * elapsed**2)
        if y < COIN_LANDING_Y:
            tail = 4 + round(10 * (1 - fade))
            color = Color("#ffe5a5" if index % 3 else "#8ff6d9").lerp(
                Color("#222745"), fade
            )
            line(
                screen.surface,
                color,
                (x, y),
                (round(x - direction_x * tail), round(y - direction_y * tail)),
                2 if index % 4 == 0 else 1,
            )
