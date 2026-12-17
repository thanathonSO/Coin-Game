"""Entry point: scale the window and route Pygame Zero events to the session."""

import os

import pgzrun
from pgzero.constants import mouse
from pgzero.keyboard import keyboard
from pgzero.screen import Screen
from pygame import Surface
from pygame.transform import smoothscale

from orbit_coins.config import WINDOW_HEIGHT, WINDOW_WIDTH
from orbit_coins.screens.session import OrbitSession
from orbit_coins.services.audio import preload_sounds
from orbit_coins.services.display import fit_display_scale

TITLE = "Orbit Coins"
os.environ["SDL_VIDEO_CENTERED"] = "1"
DISPLAY_SCALE = fit_display_scale(WINDOW_WIDTH, WINDOW_HEIGHT)
WIDTH = round(WINDOW_WIDTH * DISPLAY_SCALE)
HEIGHT = round(WINDOW_HEIGHT * DISPLAY_SCALE)

screen: Screen
session = OrbitSession()
canvas = Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
canvas_screen = Screen(canvas)


def draw() -> None:
    """Draw the frame on the logical canvas, then scale it to the window."""
    session.draw(canvas_screen)
    zoom = session.camera_zoom()
    zoomed_size = (round(WIDTH * zoom), round(HEIGHT * zoom))
    offset = ((WIDTH - zoomed_size[0]) // 2, (HEIGHT - zoomed_size[1]) // 2)
    # Pygame Zero injects `screen` at run time.
    screen.surface.blit(smoothscale(canvas, zoomed_size), offset)  # noqa: F821


def update(delta_seconds: float) -> None:
    """Advance the session by one frame."""
    preload_sounds()
    moving_left = keyboard.left or keyboard.a
    moving_right = keyboard.right or keyboard.d
    session.update(delta_seconds, moving_left, moving_right)


def on_key_down(key: int) -> None:
    """Forward a key press."""
    session.key_down(key)


def on_mouse_move(pos: tuple[int, int]) -> None:
    """Move button focus with the pointer."""
    session.point_at(_to_canvas(pos))


def on_mouse_down(pos: tuple[int, int], button: int) -> None:
    """Start a left click on a button."""
    if button == mouse.LEFT:
        session.press_at(_to_canvas(pos))


def on_mouse_up(pos: tuple[int, int], button: int) -> None:
    """Finish a left click on a button."""
    if button == mouse.LEFT:
        session.release_at(_to_canvas(pos))


def _to_canvas(pos: tuple[int, int]) -> tuple[int, int]:
    return round(pos[0] / DISPLAY_SCALE), round(pos[1] / DISPLAY_SCALE)


pgzrun.go()
