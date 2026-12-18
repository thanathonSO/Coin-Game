"""The player's ship."""

from math import cos, radians, sin, tau

from pygame import BLEND_RGB_ADD, Rect, Surface
from pygame.transform import rotozoom, smoothscale

from orbit_coins.config import DECK_TOP, PLAYFIELD_BOTTOM
from orbit_coins.core.events import CoinEvent
from orbit_coins.core.game import CoinGame
from orbit_coins.core.player import PLAYER_SPEED_PIXELS_PER_SECOND
from orbit_coins.graphics.alien_face import alien_sprite, face_for
from orbit_coins.graphics.canvas import Canvas
from orbit_coins.graphics.feedback import (
    feedback_age,
    feedback_strength,
    perfect_flash_strength,
)
from orbit_coins.graphics.palette import COMBO_TINTS
from orbit_coins.graphics.shapes import ellipse
from orbit_coins.graphics.thruster import draw_thruster
from orbit_coins.services.display import RENDER_SCALE

CATCH_SQUASH_SECONDS = 0.28
CATCH_SQUASH_AMOUNT = 0.2
THRUST_BASE_LENGTH = 16
THRUST_LENGTH_PER_TIER = 1.5
THRUST_SPEED_LENGTH = 5
THRUST_FRENZY_LENGTH = 3
THRUST_FLICKER_LENGTH = 2
THRUST_TILT_DEGREES = 24
THRUST_SWAY_DEGREES = 4
POD_OFFSET_X = 12
NOZZLE_INSET = 4


def draw_ship(
    screen: Canvas, game: CoinGame, player_x: float, visual_time: float
) -> None:
    """Draw the ship with its face, tilt and thrusters."""
    velocity_ratio = game.player.velocity_x / PLAYER_SPEED_PIXELS_PER_SECOND
    ship_x, ship_bottom = _ship_anchor(game, player_x, visual_time)
    ellipse(screen.surface, "#071020", Rect(ship_x - 22, DECK_TOP + 2, 44, 6))

    face = _squashed(alien_sprite(face_for(game, visual_time)), _catch_squash(game))
    face = _flashed(face, perfect_flash_strength(game.feedback))
    tilt_degrees = -13 * velocity_ratio
    sprite = rotozoom(face, tilt_degrees, 1)
    sprite_rect = sprite.get_rect(
        midbottom=(ship_x * RENDER_SCALE, ship_bottom * RENDER_SCALE)
    )
    nozzles = _rotated_nozzles(face.get_height(), sprite_rect.center, tilt_degrees)
    _draw_thrusters(screen, game, nozzles, velocity_ratio, visual_time)
    screen.blit_native(sprite, sprite_rect.topleft)


def _ship_anchor(
    game: CoinGame, player_x: float, visual_time: float
) -> tuple[int, int]:
    """Bottom center of the ship after hovering, bouncing and shaking."""
    catch = feedback_strength(game.feedback, CoinEvent.GOLD_CAUGHT)
    decoy = feedback_strength(game.feedback, CoinEvent.FAKE_CAUGHT)
    ship_x = round(player_x + 3 * decoy * sin(visual_time * 69))
    frenzy_bounce = 4 * abs(sin(visual_time * 11)) if game.is_frenzy else 0
    hover_y = round(2 * sin(visual_time * 7) - 5 * catch - frenzy_bounce)
    return ship_x, round(game.player.actor.bottom + hover_y)


def _rotated_nozzles(
    face_height: int, sprite_center: tuple[int, int], tilt_degrees: float
) -> list[tuple[int, int]]:
    """Where the two engine pods end up once the sprite is tilted about its center."""
    angle = radians(tilt_degrees)
    pod_y = face_height / 2 - NOZZLE_INSET * RENDER_SCALE
    return [
        (
            round(sprite_center[0] + pod_x * cos(angle) + pod_y * sin(angle)),
            round(sprite_center[1] - pod_x * sin(angle) + pod_y * cos(angle)),
        )
        for pod_x in (-POD_OFFSET_X * RENDER_SCALE, POD_OFFSET_X * RENDER_SCALE)
    ]


def _draw_thrusters(
    screen: Canvas,
    game: CoinGame,
    nozzles: list[tuple[int, int]],
    velocity_ratio: float,
    visual_time: float,
) -> None:
    tier = game.stats.combo.multiplier - 1
    boost = THRUST_BASE_LENGTH + THRUST_LENGTH_PER_TIER * tier
    boost += THRUST_SPEED_LENGTH * abs(velocity_ratio)
    boost += THRUST_FRENZY_LENGTH if game.is_frenzy else 0
    tint = COMBO_TINTS[tier]
    for side, nozzle in enumerate(nozzles):
        flicker = sin(visual_time * 41 + side * 2.1) * sin(visual_time * 23 + side)
        room_below = PLAYFIELD_BOTTOM - 1 - nozzle[1] / RENDER_SCALE
        draw_thruster(
            screen.surface,
            nozzle,
            min(boost + THRUST_FLICKER_LENGTH * flicker, room_below),
            THRUST_TILT_DEGREES * velocity_ratio + THRUST_SWAY_DEGREES * flicker,
            tint,
        )


def _catch_squash(game: CoinGame) -> float:
    age = feedback_age(game.feedback, CoinEvent.GOLD_CAUGHT)
    if age is None or age >= CATCH_SQUASH_SECONDS:
        return 0.0
    progress = age / CATCH_SQUASH_SECONDS
    return sin(progress * tau) * (1 - progress)


def _flashed(sprite: Surface, strength: float) -> Surface:
    if strength <= 0:
        return sprite
    glow_level = round(150 * strength)
    flashed = sprite.copy()
    flashed.fill((glow_level, glow_level, glow_level, 0), special_flags=BLEND_RGB_ADD)
    return flashed


def _squashed(sprite: Surface, squash: float) -> Surface:
    if abs(squash) < 0.02:
        return sprite
    width, height = sprite.get_size()
    stretched_size = (
        round(width * (1 + CATCH_SQUASH_AMOUNT * squash)),
        round(height * (1 - CATCH_SQUASH_AMOUNT * squash)),
    )
    return smoothscale(sprite, stretched_size)
