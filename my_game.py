"""Entry point: scale the window and route Pygame Zero events to the session."""

import faulthandler
import sys

from orbit_coins.services.display import RENDER_SCALE, fit_display_scale

from pgzero import loaders
from pgzero.constants import mouse
from pgzero.game import PGZeroGame
from pgzero.keyboard import keyboard
from pygame import K_F11, K_KP_ENTER, K_RETURN, KMOD_ALT, Surface, display, init, mixer

from orbit_coins.config import WINDOW_HEIGHT, WINDOW_WIDTH
from orbit_coins.graphics.canvas import Canvas
from orbit_coins.screens.session import OrbitSession
from orbit_coins.screens.settings import apply_settings, toggle_fullscreen_and_remember
from orbit_coins.services import window
from orbit_coins.services.audio import preload_sounds
from orbit_coins.services.music import load_music
from orbit_coins.services.settings import settings_store

TITLE = "Orbit Coins"
LOGICAL_SIZE = (WINDOW_WIDTH, WINDOW_HEIGHT)
DISPLAY_SCALE = fit_display_scale(WINDOW_WIDTH, WINDOW_HEIGHT)
WIDTH = round(WINDOW_WIDTH * DISPLAY_SCALE)
HEIGHT = round(WINDOW_HEIGHT * DISPLAY_SCALE)

session: OrbitSession
canvas = Canvas(Surface((WINDOW_WIDTH * RENDER_SCALE, WINDOW_HEIGHT * RENDER_SCALE)))


def draw() -> None:
    """Draw the frame on the logical canvas, then present it letterboxed."""
    session.draw(canvas)
    screen_surface = display.get_surface()
    view = window.fit_rect(screen_surface.get_size(), LOGICAL_SIZE)
    window.present(canvas.surface, screen_surface, view, session.camera_zoom())


def update(delta_seconds: float) -> None:
    """Advance the session by one frame."""
    preload_sounds()
    load_music()
    moving_left = keyboard.left or keyboard.a
    moving_right = keyboard.right or keyboard.d
    session.update(delta_seconds, moving_left, moving_right)


def on_key_down(key: int, mod: int) -> None:
    """Toggle fullscreen on F11 or Alt+Enter, otherwise forward the key press."""
    if key == K_F11 or (key in (K_RETURN, K_KP_ENTER) and mod & KMOD_ALT):
        toggle_fullscreen_and_remember()
        return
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
    surface_size = display.get_surface().get_size()
    return window.to_logical(pos, display.get_window_size(), surface_size, LOGICAL_SIZE)


def main() -> None:
    """Open the game window directly and report clean shutdowns."""
    global session
    if sys.stderr is not None:
        faulthandler.enable()
    mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=1024)
    init()
    loaders.set_root(__file__)
    engine = PGZeroGame(sys.modules[__name__])
    # The art loaders need a display format before they can convert the sprites.
    engine.screen = window.open_window((WIDTH, HEIGHT))
    engine.width, engine.height = WIDTH, HEIGHT
    engine.reinit_screen()
    apply_settings(settings_store().current)
    session = OrbitSession()
    try:
        engine.run()
    except SystemExit as exit_request:
        if exit_request.code == 0:
            print("Orbit Coins closed: Pygame Zero quit shortcut.")
        raise
    if session.quit_requested:
        print("Orbit Coins closed: Quit selected in the menu.")
    else:
        print("Orbit Coins closed: window close requested.")


if __name__ == "__main__":
    main()
elif getattr(sys, "_pgzrun", False):
    window.open_window((WIDTH, HEIGHT))
    apply_settings(settings_store().current)
    session = OrbitSession()
