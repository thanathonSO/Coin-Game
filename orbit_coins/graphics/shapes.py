"""pygame.draw with logical coordinates: scaled up when drawing onto a Canvas."""

from weakref import WeakSet

import pygame.draw as raw
from pygame import Rect, Surface

from orbit_coins.services.display import RENDER_SCALE

_canvas_surfaces: WeakSet[Surface] = WeakSet()


def register_canvas_surface(surface: Surface) -> None:
    _canvas_surfaces.add(surface)


def _is_scaled(surface: Surface) -> bool:
    return RENDER_SCALE != 1 and surface in _canvas_surfaces


def _length(value: float) -> int:
    return round(value * RENDER_SCALE)


def _width(width: int) -> int:
    return max(1, _length(width)) if width > 0 else 0


def _point(point) -> tuple[int, int]:
    return _length(point[0]), _length(point[1])


def _box(box) -> Rect:
    box = Rect(box)
    return Rect(_length(box.x), _length(box.y), _length(box.w), _length(box.h))


def rect(surface, color, box, width=0, border_radius=0):
    if not _is_scaled(surface):
        return raw.rect(surface, color, box, width, border_radius=border_radius)
    return raw.rect(
        surface, color, _box(box), _width(width), border_radius=_length(border_radius)
    )


def ellipse(surface, color, box, width=0):
    if not _is_scaled(surface):
        return raw.ellipse(surface, color, box, width)
    return raw.ellipse(surface, color, _box(box), _width(width))


def circle(surface, color, center, radius, width=0):
    if not _is_scaled(surface):
        return raw.circle(surface, color, center, radius, width)
    return raw.circle(surface, color, _point(center), _length(radius), _width(width))


def line(surface, color, start, end, width=1):
    if not _is_scaled(surface):
        return raw.line(surface, color, start, end, width)
    return raw.line(surface, color, _point(start), _point(end), _width(width))


def lines(surface, color, closed, points, width=1):
    if not _is_scaled(surface):
        return raw.lines(surface, color, closed, points, width)
    return raw.lines(surface, color, closed, [_point(p) for p in points], _width(width))


def polygon(surface, color, points, width=0):
    if not _is_scaled(surface):
        return raw.polygon(surface, color, points, width)
    return raw.polygon(surface, color, [_point(p) for p in points], _width(width))


def arc(surface, color, box, start_angle, stop_angle, width=1):
    if not _is_scaled(surface):
        return raw.arc(surface, color, box, start_angle, stop_angle, width)
    return raw.arc(surface, color, _box(box), start_angle, stop_angle, _width(width))
