"""Render the gameplay symbols at the current canvas resolution."""

from enum import StrEnum
from functools import cache

from pgzero import ptext
from pgzero.loaders import images
from pygame import Rect, Surface
from pygame.transform import smoothscale

from orbit_coins.config import WINDOW_WIDTH
from orbit_coins.graphics.canvas import Canvas
from orbit_coins.graphics.easing import clamp
from orbit_coins.services.display import RENDER_SCALE


class EventIcon(StrEnum):
    STORM = "storm"
    SWEEP = "sweep"
    FRENZY = "frenzy"
    RUSH = "rush"
    READY = "ready"
    CLEARED = "cleared"
    LIFE_GAIN = "life_gain"
    LEVEL = "result_level"
    GOLD = "result_gold"
    BONUS = "bonus_coin"
    RAINBOW = "rainbow_coin"


_ATLAS_CELLS = {
    EventIcon.STORM: (0, 0),
    EventIcon.SWEEP: (1, 0),
    EventIcon.FRENZY: (2, 0),
    EventIcon.RUSH: (0, 1),
    EventIcon.READY: (1, 1),
    EventIcon.CLEARED: (2, 1),
    EventIcon.LIFE_GAIN: (1, 2),
}
_LABEL_GAP = 6
_EDGE_PADDING = 8


def prepare_event_icons() -> None:
    """Load the source artwork before it can interrupt play."""
    for icon in EventIcon:
        _icon_art(icon)


def draw_event_icon(
    screen: Canvas,
    icon: EventIcon,
    center: tuple[float, float],
    size: int,
    alpha: float = 1.0,
) -> None:
    if alpha <= 0:
        return
    image = _scaled_icon(icon, size)
    image.set_alpha(round(255 * min(alpha, 1.0)))
    screen.blit_hires_centered(image, center)


def draw_icon_label(
    screen: Canvas,
    icon: EventIcon,
    text: str,
    center: tuple[float, float],
    icon_size: int,
    *,
    text_image: Surface | None = None,
    **text_style,
) -> None:
    """Center the symbol and text as one group, keeping it inside the playfield."""
    if text_image is None:
        font = ptext.getfont(
            fontname=text_style["fontname"],
            fontsize=round(text_style["fontsize"] * RENDER_SCALE),
        )
        text_width = font.size(text)[0] / RENDER_SCALE
    else:
        text_width = text_image.get_width() / RENDER_SCALE
    group_width = icon_size + _LABEL_GAP + text_width
    center_x, center_y = center
    left = clamp(
        center_x - group_width / 2,
        _EDGE_PADDING,
        WINDOW_WIDTH - _EDGE_PADDING - group_width,
    )
    draw_event_icon(
        screen,
        icon,
        (left + icon_size / 2, center_y),
        icon_size,
        text_style.get("alpha", 1.0),
    )
    text_left = left + icon_size + _LABEL_GAP
    if text_image is not None:
        screen.blit_hires_centered(text_image, (text_left + text_width / 2, center_y))
    else:
        screen.draw.text(text, midleft=(text_left, center_y), **text_style)


@cache
def _icon_art(icon: EventIcon) -> Surface:
    if icon in _ATLAS_CELLS:
        atlas = images.event_icons
        column, row = _ATLAS_CELLS[icon]
        cell_width = atlas.get_width() // 3
        cell_height = atlas.get_height() // 3
        artwork = atlas.subsurface(
            Rect(column * cell_width, row * cell_height, cell_width, cell_height)
        )
    else:
        artwork = getattr(images, icon.value)
    return artwork.subsurface(artwork.get_bounding_rect(min_alpha=24))


@cache
def _scaled_icon(icon: EventIcon, size: int) -> Surface:
    artwork = _icon_art(icon)
    ratio = size * RENDER_SCALE / max(artwork.get_size())
    dimensions = tuple(max(1, round(length * ratio)) for length in artwork.get_size())
    return smoothscale(artwork, dimensions)
