"""Sprite art redrawn as vectors so it stays sharp at any render scale.

At RENDER_SCALE 1 the original PNGs are used for the standard sprites.
"""

from functools import cache

import numpy as np
from pgzero.loaders import images
from pygame import SRCALPHA, Rect, Surface
from pygame.draw import circle, ellipse, line, polygon, rect
from pygame.surfarray import blit_array, pixels_alpha, pixels3d
from pygame.transform import smoothscale

from orbit_coins.services.display import RENDER_SCALE

OVERSAMPLE = 4
PNG_SPRITES = ("alien", "coins", "fake_coin", "bonus_coin")
POWER_SIZE = 38
COIN_SIZE = 36
ALIEN_SIZE = (58, 54)


class _Brush:
    """Draws in logical sprite pixels onto an oversampled surface."""

    def __init__(self, size: tuple[int, int]) -> None:
        self.factor = RENDER_SCALE * OVERSAMPLE
        self.size = size
        self.surface = Surface((size[0] * self.factor, size[1] * self.factor), SRCALPHA)

    def _u(self, value: float) -> int:
        return round(value * self.factor)

    def _p(self, point) -> tuple[int, int]:
        return self._u(point[0]), self._u(point[1])

    def circle(self, color, center, radius) -> None:
        circle(self.surface, color, self._p(center), self._u(radius))

    def ellipse(self, color, box) -> None:
        ellipse(self.surface, color, self._box(box))

    def rect(self, color, box, radius: float = 0) -> None:
        rect(self.surface, color, self._box(box), border_radius=self._u(radius))

    def line(self, color, start, end, width: float) -> None:
        line(self.surface, color, self._p(start), self._p(end), self._u(width))

    def polygon(self, color, points) -> None:
        polygon(self.surface, color, [self._p(p) for p in points])

    def _box(self, box) -> Rect:
        x, y, w, h = box
        return Rect(self._u(x), self._u(y), self._u(w), self._u(h))

    def finish(self) -> Surface:
        final = (self.size[0] * RENDER_SCALE, self.size[1] * RENDER_SCALE)
        artwork = smoothscale(self.surface.premul_alpha(), final)
        # Restore straight alpha for normal blits after filtering the edges.
        rgb = pixels3d(artwork)
        alpha = pixels_alpha(artwork)
        visible = alpha > 0
        rgb[visible] = np.clip(
            np.rint(rgb[visible] * (255.0 / alpha[visible, None])), 0, 255
        ).astype(np.uint8)
        return artwork


def art(name: str) -> Surface:
    """Sprite named like its PNG, at logical size times RENDER_SCALE."""
    if RENDER_SCALE == 1 and name in PNG_SPRITES:
        return getattr(images, name)
    return _ART_BUILDERS[name]()


@cache
def _alien() -> Surface:
    brush = _Brush(ALIEN_SIZE)
    shell, shell_light = (117, 220, 188), (136, 238, 204)
    stalk, ball, ball_edge = (96, 205, 175), (174, 255, 227), (120, 220, 190)
    pod, pod_light = (54, 142, 126), (74, 166, 146)
    visor_rim, visor = (16, 43, 66), (21, 52, 73)
    for center_x in (16.5, 41.5):
        brush.polygon(
            pod,
            (
                (center_x - 7.5, 45),
                (center_x + 7.5, 45),
                (center_x + 5.5, 51.6),
                (center_x - 5.5, 51.6),
            ),
        )
        brush.ellipse(pod, (center_x - 5.5, 49, 11, 3.2))
        brush.rect(pod_light, (center_x - 7.5, 45, 15, 2.2), radius=1)
    for side in (-1, 1):
        ball_x = 29 + side * 17.5
        brush.line(stalk, (29 + side * 15.5, 17), (ball_x, 9), 2.6)
        brush.circle(ball_edge, (ball_x, 8.6), 4.3)
        brush.circle(ball, (ball_x, 8.6), 3.5)
    brush.rect(shell_light, (2, 15.6, 54, 30.8), radius=13)
    brush.rect(shell, (3.2, 16.8, 51.6, 28.4), radius=12)
    brush.rect(visor_rim, (10, 20, 38, 21), radius=9.5)
    brush.rect(visor, (11.8, 21.8, 34.4, 17.4), radius=8)
    brush.line(shell_light, (19, 41.4), (39, 41.4), 1.1)
    return brush.finish()


def _coin(rim, body, edge, mark, symbol: str) -> Surface:
    brush = _Brush((COIN_SIZE, COIN_SIZE))
    brush.circle(edge, (17.5, 18.6), 15.9)
    brush.circle(rim, (17.5, 17.1), 16.1)
    brush.circle(body, (17.5, 17.1), 11.2)
    center_x, center_y = (17.8, 17.4) if symbol == "plus" else (17.6, 16.5)
    half, thickness = 6.2, 3.5
    brush.rect(
        mark,
        (center_x - half, center_y - thickness / 2, half * 2, thickness),
        radius=0.5,
    )
    if symbol == "plus":
        brush.rect(
            mark,
            (center_x - thickness / 2, center_y - half, thickness, half * 2),
            radius=0.5,
        )
    return brush.finish()


@cache
def _gold_coin() -> Surface:
    return _coin(
        (255, 213, 108), (219, 155, 55), (163, 103, 46), (255, 247, 198), "plus"
    )


@cache
def _fake_coin() -> Surface:
    return _coin(
        (255, 115, 133), (191, 60, 89), (137, 48, 77), (255, 252, 247), "minus"
    )


@cache
def comet_coin() -> Surface:
    """A jagged ember with an X that reads at the same size as a coin."""
    brush = _Brush((COIN_SIZE, COIN_SIZE))
    brush.polygon(
        (238, 98, 101),
        ((12, 2), (25, 4), (32, 10), (35, 21), (27, 33), (14, 35), (4, 28), (1, 16)),
    )
    brush.polygon(
        (101, 35, 57),
        ((13, 5), (24, 7), (29, 12), (32, 21), (25, 30), (15, 32), (7, 26), (4, 17)),
    )
    brush.polygon((155, 53, 67), ((13, 5), (24, 7), (14, 14), (4, 17)))
    brush.polygon((76, 26, 53), ((25, 30), (15, 32), (7, 26), (20, 23), (32, 21)))
    brush.line((255, 232, 234), (13, 14), (23, 24), 3)
    brush.line((255, 232, 234), (23, 14), (13, 24), 3)
    return brush.finish()


@cache
def _bonus_coin() -> Surface:
    return _coin(
        (108, 215, 255), (54, 155, 219), (46, 103, 163), (198, 247, 255), "plus"
    )


@cache
def _rainbow_coin() -> Surface:
    """Hue sweeps across the coin; rim and body share it, the body a little darker."""
    base = _gold_coin()
    size = base.get_size()
    coverage = pixels_alpha(base).copy()
    columns, rows = np.meshgrid(
        np.linspace(-1, 1, size[0]), np.linspace(-1, 1, size[1]), indexing="ij"
    )
    sweep = np.clip((columns * 0.55 + rows * 0.83) / 1.4, -1, 1)
    hue = 0.92 * (sweep + 1) / 2
    body_share = np.clip((0.70 - np.hypot(columns, rows)) / 0.03, 0, 1)
    saturation = 0.55 + 0.07 * body_share
    value = 0.98 - 0.18 * body_share
    colors = (_hsv_to_rgb(hue, saturation, value) * 255).astype(np.uint8)
    surface = Surface(size, SRCALPHA)
    blit_array(surface, colors)
    pixels_alpha(surface)[:] = coverage
    return _with_mark(surface, (224, 255, 255))


def _hsv_to_rgb(hue, saturation, value) -> np.ndarray:
    sector = np.floor(hue * 6).astype(int) % 6
    fraction = hue * 6 - np.floor(hue * 6)
    p = value * (1 - saturation)
    q = value * (1 - fraction * saturation)
    t = value * (1 - (1 - fraction) * saturation)
    choices = (
        (value, t, p),
        (q, value, p),
        (p, value, t),
        (p, q, value),
        (t, p, value),
        (value, p, q),
    )
    return np.stack(
        [
            np.choose(sector, [choice[channel] for choice in choices])
            for channel in range(3)
        ],
        axis=-1,
    )


def _with_mark(surface: Surface, mark) -> Surface:
    brush = _Brush((COIN_SIZE, COIN_SIZE))
    center_x, center_y, half, thickness = 17.8, 17.4, 6.2, 3.5
    brush.rect(
        mark,
        (center_x - half, center_y - thickness / 2, half * 2, thickness),
        radius=0.5,
    )
    brush.rect(
        mark,
        (center_x - thickness / 2, center_y - half, thickness, half * 2),
        radius=0.5,
    )
    surface.blit(brush.finish(), (0, 0))
    return surface


def _power_orb(brush: _Brush, rim, glow, body) -> None:
    middle = POWER_SIZE / 2
    brush.circle(glow, (middle, middle), middle)
    brush.circle(rim, (middle, middle), middle - 2.2)
    brush.circle(body, (middle, middle), middle - 4.6)
    shine = tuple(round(channel + (255 - channel) * 0.22) for channel in body)
    brush.ellipse(shine, (10.5, 7.2, 12, 4.4))


@cache
def _power_magnet() -> Surface:
    brush = _Brush((POWER_SIZE, POWER_SIZE))
    _power_orb(brush, (190, 150, 255), (150, 105, 255, 70), (44, 28, 86))
    red, red_dark, steel = (255, 96, 112), (205, 58, 82), (232, 240, 255)
    center_x, center_y, outer, thickness = 19.0, 20.5, 8.6, 4.4
    brush.circle(red_dark, (center_x, center_y + 0.8), outer)
    brush.circle(red, (center_x, center_y), outer)
    brush.circle((44, 28, 86), (center_x, center_y), outer - thickness)
    brush.rect((44, 28, 86), (center_x - outer, center_y - 9.5, outer * 2, 9.5))
    leg_top = center_y - 8.5
    for leg_left in (center_x - outer, center_x + outer - thickness):
        brush.rect(red, (leg_left, leg_top, thickness, 8.6))
        brush.rect(steel, (leg_left, leg_top - 0.2, thickness, 3.4), radius=0.6)
    return brush.finish()


@cache
def _power_shield() -> Surface:
    brush = _Brush((POWER_SIZE, POWER_SIZE))
    _power_orb(brush, (120, 232, 255), (70, 200, 245, 70), (14, 46, 74))
    outline = (
        (19, 8.2),
        (28.4, 11.6),
        (27.4, 20.5),
        (19, 29.6),
        (10.6, 20.5),
        (9.6, 11.6),
    )
    inner = (
        (19, 11.4),
        (25.4, 13.8),
        (24.7, 20.0),
        (19, 26.2),
        (13.3, 20.0),
        (12.6, 13.8),
    )
    brush.polygon((198, 250, 255), outline)
    brush.polygon((52, 190, 228), inner)
    brush.polygon((140, 232, 252), ((19, 11.4), (25.4, 13.8), (24.7, 20.0), (19, 26.2)))
    return brush.finish()


_ART_BUILDERS = {
    "alien": _alien,
    "coins": _gold_coin,
    "fake_coin": _fake_coin,
    "bonus_coin": _bonus_coin,
    "rainbow_coin": _rainbow_coin,
    "power_magnet": _power_magnet,
    "power_shield": _power_shield,
}
