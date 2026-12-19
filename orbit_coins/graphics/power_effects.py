"""Shield bubble, magnet field and the glow of a falling pickup."""

from functools import cache
from math import pi, sin, tau

import numpy as np
from pygame import SRCALPHA, Color, Surface
from pygame.surfarray import pixels3d, pixels_alpha

from orbit_coins.core.coin import FallingCoin
from orbit_coins.core.game import CoinGame
from orbit_coins.core.powerups import MAGNET_REACH, MAGNET_SECONDS, SHIELD_SECONDS
from orbit_coins.graphics.canvas import Canvas
from orbit_coins.graphics.shapes import arc, circle
from orbit_coins.services.display import RENDER_SCALE

SHIELD_RADIUS = 40
SHIELD_COLOR = (120, 232, 255)
SHIELD_WARNING_SECONDS = 3.0
MAGNET_RADIUS = 48
MAGNET_COLOR = Color("#b896ff")
MAGNET_DASHES = 12
MAGNET_SPIN = 1.6
TETHER_DOTS = 6
FIELD_BACKGROUND = Color("#120f2c")
PICKUP_RING_COLORS = {"power_magnet": "#c7a6ff", "power_shield": "#9ef1ff"}


def draw_magnet_field(
    screen: Canvas, game: CoinGame, ship_center: tuple[int, int], visual_time: float
) -> None:
    """Spinning dashed ring that shrinks as the magnet runs out, plus pull lines."""
    seconds_left = game.powers.active.magnet_seconds_left
    if seconds_left <= 0:
        return
    share = seconds_left / MAGNET_SECONDS
    dash_count = max(1, round(MAGNET_DASHES * share))
    dash_angle = tau / MAGNET_DASHES
    spin = visual_time * MAGNET_SPIN
    glow = 0.55 + 0.25 * sin(visual_time * 5)
    color = FIELD_BACKGROUND.lerp(MAGNET_COLOR, glow)
    box = (
        ship_center[0] - MAGNET_RADIUS,
        ship_center[1] - MAGNET_RADIUS,
        MAGNET_RADIUS * 2,
        MAGNET_RADIUS * 2,
    )
    for index in range(dash_count):
        start = pi / 2 + spin + index * dash_angle
        arc(screen.surface, color, box, start, start + dash_angle * 0.55, 2)
    for coin in _pulled_coins(game):
        _draw_tether(screen, coin, ship_center, visual_time)


def _pulled_coins(game: CoinGame) -> list[FallingCoin]:
    coins = [game.drops.gold_coin]
    if game.drops.is_bonus_falling:
        coins.append(game.drops.bonus_coin)
    ship_x = game.player.actor.x
    return [
        coin
        for coin in coins
        if coin.is_released and abs(coin.actor.x - ship_x) <= MAGNET_REACH
    ]


def _draw_tether(
    screen: Canvas,
    coin: FallingCoin,
    ship_center: tuple[int, int],
    visual_time: float,
) -> None:
    """Dots that drift from the coin toward the ship."""
    start_x, start_y = coin.actor.pos
    end_x, end_y = ship_center
    for index in range(TETHER_DOTS):
        travel = (index / TETHER_DOTS + visual_time * 1.8) % 1
        x = start_x + (end_x - start_x) * travel
        y = start_y + (end_y - start_y) * travel
        fade = sin(pi * travel)
        circle(
            screen.surface,
            FIELD_BACKGROUND.lerp(MAGNET_COLOR, 0.8 * fade),
            (round(x), round(y)),
            2,
        )


def draw_shield_bubble(
    screen: Canvas, game: CoinGame, ship_center: tuple[int, int], visual_time: float
) -> None:
    """See-through bubble around the ship, blinking when it is about to expire."""
    seconds_left = game.powers.active.shield_seconds_left
    if seconds_left <= 0:
        return
    opacity = 0.85 + 0.15 * sin(visual_time * 4)
    if seconds_left < SHIELD_WARNING_SECONDS:
        opacity *= 0.55 + 0.45 * sin(visual_time * 16) ** 2
    bubble = _bubble()
    bubble.set_alpha(round(255 * opacity))
    screen.blit_hires_centered(bubble, ship_center)
    share = seconds_left / SHIELD_SECONDS
    rim_radius = SHIELD_RADIUS + 4
    box = (
        ship_center[0] - rim_radius,
        ship_center[1] - rim_radius,
        rim_radius * 2,
        rim_radius * 2,
    )
    arc(screen.surface, Color(SHIELD_COLOR), box, pi / 2, pi / 2 + tau * share, 2)


@cache
def _bubble() -> Surface:
    """Glassy disc: clear in the middle, bright toward the rim."""
    radius = SHIELD_RADIUS * RENDER_SCALE
    size = 2 * radius + 4 * RENDER_SCALE
    bubble = Surface((size, size), SRCALPHA)
    coordinates = np.arange(size) - size / 2 + 0.5
    distance = np.hypot(*np.meshgrid(coordinates, coordinates, indexing="ij")) / radius
    inside = np.clip(1 - distance, 0, 1)
    edge = np.clip(1 - np.abs(distance - 1) * radius / (1.6 * RENDER_SCALE), 0, 1)
    fresnel = (distance <= 1) * (18 + 90 * np.clip(distance, 0, 1) ** 4)
    highlight = np.clip(
        1
        - np.hypot(
            *np.meshgrid(
                coordinates + radius * 0.35, coordinates + radius * 0.4, indexing="ij"
            )
        )
        / (radius * 0.35),
        0,
        1,
    )
    alpha = np.clip(fresnel + 200 * edge + 70 * highlight**2 * (inside > 0), 0, 255)
    pixels3d(bubble)[:] = SHIELD_COLOR
    pixels_alpha(bubble)[:] = alpha.astype(np.uint8)
    return bubble


def draw_pickup_ring(
    screen: Canvas, sprite_name: str, center: tuple[int, int], visual_time: float
) -> None:
    """A soft ring that breathes around a falling pickup so it reads as special."""
    pulse = (visual_time * 1.6) % 1
    radius = round(21 + 12 * pulse)
    color = Color(PICKUP_RING_COLORS[sprite_name]).lerp(FIELD_BACKGROUND, pulse)
    circle(screen.surface, color, center, radius, 2)
