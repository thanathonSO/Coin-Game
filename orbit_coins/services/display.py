"""Window scaling."""

import os
import sys

from pygame import display

MIN_DISPLAY_SCALE = 1.0
MAX_DISPLAY_SCALE = 2.0
SCREEN_WIDTH_SHARE = 0.9
SCREEN_HEIGHT_SHARE = 0.82
HIGH_RESOLUTION_RENDER_SCALE = 2
HIGH_RESOLUTION_DESKTOP_HEIGHT = 900


def fit_display_scale(logical_width: int, logical_height: int) -> float:
    """Largest scale that leaves room for window borders and the taskbar."""
    display.init()
    desktop_width, desktop_height = display.get_desktop_sizes()[0]
    scale = min(
        desktop_width * SCREEN_WIDTH_SHARE / logical_width,
        desktop_height * SCREEN_HEIGHT_SHARE / logical_height,
    )
    return max(MIN_DISPLAY_SCALE, min(MAX_DISPLAY_SCALE, scale))


def _choose_render_scale() -> int:
    """Pixels drawn per logical pixel; fixed for the whole run so caches stay valid."""
    os.environ.setdefault("SDL_VIDEO_CENTERED", "1")
    if sys.platform == "win32":
        # SDL reads these hints when the video subsystem starts.
        os.environ.setdefault("SDL_WINDOWS_DPI_AWARENESS", "permonitorv2")
        os.environ.setdefault("SDL_WINDOWS_DPI_SCALING", "0")
    override = os.environ.get("ORBIT_RENDER_SCALE")
    if override in ("1", "2", "3"):
        return int(override)
    display.init()
    _, desktop_height = display.get_desktop_sizes()[0]
    if desktop_height >= HIGH_RESOLUTION_DESKTOP_HEIGHT:
        return HIGH_RESOLUTION_RENDER_SCALE
    return 1


RENDER_SCALE = _choose_render_scale()
