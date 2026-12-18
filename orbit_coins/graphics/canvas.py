from weakref import WeakKeyDictionary

from pgzero.screen import Screen
from pygame import Rect, Surface
from pygame.transform import smoothscale

from orbit_coins.graphics.shapes import register_canvas_surface
from orbit_coins.services.display import RENDER_SCALE

POSITION_KEYS = (
    "topleft",
    "midtop",
    "topright",
    "midleft",
    "center",
    "midright",
    "bottomleft",
    "midbottom",
    "bottomright",
)
_scaled_images: WeakKeyDictionary[Surface, Surface] = WeakKeyDictionary()


def _scaled_point(point) -> tuple[int, int]:
    if RENDER_SCALE == 1:
        return tuple(point)
    return round(point[0] * RENDER_SCALE), round(point[1] * RENDER_SCALE)


class _ScaledDraw:
    """The parts of pgzero's screen.draw the game uses, in logical coordinates."""

    def __init__(self, screen: Screen) -> None:
        self._draw = screen.draw

    def text(self, text: str, pos=None, **options) -> None:
        options["fontsize"] = round(options["fontsize"] * RENDER_SCALE)
        for key in POSITION_KEYS:
            if key in options:
                options[key] = _scaled_point(options[key])
        if pos is not None:
            pos = _scaled_point(pos)
        self._draw.text(text, pos, **options)

    def filled_rect(self, box, color) -> None:
        box = Rect(box)
        self._draw.filled_rect(
            Rect(
                round(box.x * RENDER_SCALE),
                round(box.y * RENDER_SCALE),
                round(box.w * RENDER_SCALE),
                round(box.h * RENDER_SCALE),
            ),
            color,
        )


class Canvas:
    """Draws the game in logical pixels onto a surface RENDER_SCALE times larger."""

    def __init__(self, surface: Surface) -> None:
        self.surface = surface
        register_canvas_surface(surface)
        self.draw = _ScaledDraw(Screen(surface))

    def blit(self, image: Surface, position) -> None:
        """Draw a logical-size image, enlarging it to the canvas resolution."""
        self.blit_native(_enlarged(image), _scaled_point(_top_left(position)))

    def blit_native(self, image: Surface, position) -> None:
        """Draw an image that is already at canvas resolution at a physical position."""
        self.surface.blit(image, _top_left(position))

    def blit_hires(self, image: Surface, position) -> None:
        """Draw a canvas-resolution image at a logical position."""
        self.surface.blit(image, _scaled_point(_top_left(position)))

    def blit_hires_centered(self, image: Surface, center) -> None:
        """Draw a canvas-resolution image centred on a logical point."""
        box = image.get_rect(center=_scaled_point(center))
        self.surface.blit(image, box.topleft)


def _top_left(position) -> tuple[int, int]:
    return position.topleft if isinstance(position, Rect) else tuple(position)


def _enlarged(image: Surface) -> Surface:
    if RENDER_SCALE == 1:
        return image
    enlarged = _scaled_images.get(image)
    if enlarged is None:
        size = (image.get_width() * RENDER_SCALE, image.get_height() * RENDER_SCALE)
        enlarged = smoothscale(image, size)
        _scaled_images[image] = enlarged
    enlarged.set_alpha(image.get_alpha())
    return enlarged
