from logging import getLogger

import pygame
from pygame import FULLSCREEN, RESIZABLE, Rect, Surface, display
from pygame.transform import smoothscale

LETTERBOX_COLOR = (6, 12, 27)

_logger = getLogger(__name__)
_windowed_size: tuple[int, int] | None = None
_presentation_buffer: Surface | None = None


def open_window(size: tuple[int, int]) -> Surface:
    """Open a window whose resize events are managed by Pygame."""
    # Pygame 2.6.1 can retain a freed Window.from_display_module() in SDL events.
    return display.set_mode(size, RESIZABLE)


def is_fullscreen() -> bool:
    """Whether the game fills the screen."""
    return _windowed_size is not None


def toggle_fullscreen() -> None:
    """Switch between fullscreen and the last window size."""
    global _windowed_size
    try:
        if _windowed_size is None:
            windowed_size = display.get_window_size()
            display.set_mode(display.get_desktop_sizes()[0], FULLSCREEN)
            _windowed_size = windowed_size
        else:
            open_window(_windowed_size)
            _windowed_size = None
    except pygame.error as error:
        _logger.warning("Could not change fullscreen mode: %s", error)


def fit_rect(window_size: tuple[int, int], logical_size: tuple[int, int]) -> Rect:
    """Largest rectangle with the logical aspect ratio, centred in the window."""
    scale = min(window_size[0] / logical_size[0], window_size[1] / logical_size[1])
    size = (round(logical_size[0] * scale), round(logical_size[1] * scale))
    view = Rect((0, 0), size)
    view.center = (window_size[0] // 2, window_size[1] // 2)
    return view


def to_logical(
    position: tuple[int, int],
    window_size: tuple[int, int],
    surface_size: tuple[int, int],
    logical_size: tuple[int, int],
) -> tuple[int, int]:
    if min(window_size) <= 0:
        return (-1, -1)
    view = fit_rect(surface_size, logical_size)
    x = position[0] * surface_size[0] // window_size[0]
    y = position[1] * surface_size[1] // window_size[1]
    if not view.collidepoint(x, y):
        return (-1, -1)
    return (
        (x - view.x) * logical_size[0] // view.width,
        (y - view.y) * logical_size[1] // view.height,
    )


def present(canvas: Surface, window: Surface, view: Rect, zoom: float = 1.0) -> None:
    """Show the canvas inside the view, optionally punched in around its centre."""
    global _presentation_buffer
    if not view.width or not view.height:
        window.fill(LETTERBOX_COLOR)
        return
    width, height = window.get_size()
    if view.width < width:
        window.fill(LETTERBOX_COLOR, (0, 0, view.left, height))
        window.fill(LETTERBOX_COLOR, (view.right, 0, width - view.right, height))
    if view.height < height:
        window.fill(LETTERBOX_COLOR, (0, 0, width, view.top))
        window.fill(LETTERBOX_COLOR, (0, view.bottom, width, height - view.bottom))
    shown = Rect((0, 0), (round(view.width * zoom), round(view.height * zoom)))
    shown.center = view.center
    artwork = canvas
    if shown.size != canvas.get_size():
        if (
            _presentation_buffer is None
            or _presentation_buffer.get_size() != shown.size
        ):
            _presentation_buffer = Surface(shown.size, 0, canvas)
        artwork = smoothscale(canvas, shown.size, _presentation_buffer)
    previous_clip = window.get_clip()
    window.set_clip(previous_clip.clip(view))
    window.blit(artwork, shown.topleft)
    window.set_clip(previous_clip)
