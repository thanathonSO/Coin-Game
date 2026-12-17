"""Window scaling."""

from pygame import display

MIN_DISPLAY_SCALE = 1.0
MAX_DISPLAY_SCALE = 2.0
SCREEN_WIDTH_SHARE = 0.9
SCREEN_HEIGHT_SHARE = 0.82


def fit_display_scale(logical_width: int, logical_height: int) -> float:
    """Largest scale that leaves room for window borders and the taskbar."""
    display.init()
    desktop_width, desktop_height = display.get_desktop_sizes()[0]
    scale = min(
        desktop_width * SCREEN_WIDTH_SHARE / logical_width,
        desktop_height * SCREEN_HEIGHT_SHARE / logical_height,
    )
    return max(MIN_DISPLAY_SCALE, min(MAX_DISPLAY_SCALE, scale))
