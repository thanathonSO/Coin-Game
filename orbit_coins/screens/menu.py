"""Main menu artwork and title."""

from functools import cache
from math import sin

from pgzero.loaders import images
from pygame import SRCALPHA, Rect, Surface

from orbit_coins.config import WINDOW_HEIGHT, WINDOW_WIDTH
from orbit_coins.graphics.canvas import Canvas
from orbit_coins.graphics.shapes import circle, line
from orbit_coins.graphics.surfaces import scaled_to_cover
from orbit_coins.graphics.widgets import draw_shortcut
from orbit_coins.services.audio import is_muted
from orbit_coins.services.display import RENDER_SCALE
from orbit_coins.services.typography import DISPLAY_FONT, UI_FONT

MENU_SPARKLES = ((371, 98), (330, 213), (642, 137), (413, 312), (683, 360))


def draw_main_menu(screen: Canvas, elapsed_seconds: float) -> None:
    """Draw the main menu without its buttons."""
    screen.blit_hires(_menu_background(), (0, 0))
    sparkle = _sparkle()
    for index, (spark_x, spark_y) in enumerate(MENU_SPARKLES):
        intensity = (sin(elapsed_seconds * 1.9 + 1.6 * index) + 1) / 2
        sparkle.set_alpha(round(22 + 143 * intensity**2))
        screen.blit(sparkle, (spark_x - 5, spark_y - 5))

    screen.draw.text(
        "ORBIT",
        topleft=(38, 46),
        fontname=DISPLAY_FONT,
        fontsize=104,
        color="#f0f6ff",
        shadow=(1, 1),
        scolor="#3d578c",
    )
    screen.draw.text(
        "COINS",
        topleft=(39, 123),
        fontname=DISPLAY_FONT,
        fontsize=111,
        color="#ffd584",
        gcolor="#f7a743",
        shadow=(1, 1),
        scolor="#553535",
    )
    screen.draw.text(
        "Catch gold. Dodge decoys.",
        topleft=(44, 249),
        fontname=UI_FONT,
        fontsize=22,
        color="#c1cee9",
    )
    shortcut_y = WINDOW_HEIGHT - 34
    draw_shortcut(screen, 44, shortcut_y, ("Enter",), "Select")
    draw_shortcut(screen, 171, shortcut_y, ("M",), "Unmute" if is_muted() else "Mute")


@cache
def _menu_background() -> Surface:
    bounds = Rect(0, 0, WINDOW_WIDTH * RENDER_SCALE, WINDOW_HEIGHT * RENDER_SCALE)
    cover = scaled_to_cover(images.menu_cover, bounds.size)
    background = Surface(bounds.size).convert()
    artwork_x = round((bounds.width - cover.get_width()) * 0.76)
    artwork_y = (bounds.height - cover.get_height()) // 2
    background.blit(cover, (artwork_x, artwork_y))
    shade = Surface(bounds.size, SRCALPHA)
    shade_width = 435 * RENDER_SCALE
    for x in range(shade_width):
        opacity = round(205 * (1 - x / shade_width) ** 1.7)
        line(shade, (6, 12, 27, opacity), (x, 0), (x, bounds.bottom - 1))
    background.blit(shade, (0, 0))
    return background


@cache
def _sparkle() -> Surface:
    sparkle = Surface((11, 11), SRCALPHA)
    for radius, alpha in ((5, 15), (3, 39), (2, 73)):
        circle(sparkle, (170, 195, 255, alpha), (5, 5), radius)
    line(sparkle, (197, 216, 255, 150), (2, 5), (8, 5))
    line(sparkle, (197, 216, 255, 150), (5, 2), (5, 8))
    sparkle.set_at((5, 5), (233, 240, 255, 240))
    return sparkle
