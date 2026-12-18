"""Engine flames."""

from functools import cache
from math import exp

from pygame import SRCALPHA, Color, Surface
from pygame.draw import rect
from pygame.transform import rotozoom, smoothscale

from orbit_coins.services.display import RENDER_SCALE

SUPERSAMPLE = 4
FLAME_HALF_WIDTH = 5.5
GLOW_EXTRA_HALF_WIDTH = 3.0
TIP_SHAPE_EXPONENT = 0.75
BELLY_POSITION = 0.22
BELLY_SPREAD = 0.2
BELLY_BULGE = 0.22
TOP_OVERLAP = 6
ANGLE_STEP_DEGREES = 3
LAYERS = (
    # (length share, half-width share, peak alpha, blend toward white)
    (1.0, 1.0 + GLOW_EXTRA_HALF_WIDTH / FLAME_HALF_WIDTH, 110, 0.0),
    (0.9, 1.0, 255, 0.2),
    (0.6, 0.5, 255, 0.8),
)


def draw_thruster(
    target: Surface,
    nozzle: tuple[int, int],  # canvas pixels
    length: float,
    tilt_degrees: float,
    tint: tuple[int, int, int],
) -> None:
    """Draw a soft teardrop flame from the nozzle, trailing away from motion."""
    sprite = _flame_sprite(
        max(6, round(length)), round(tilt_degrees / ANGLE_STEP_DEGREES), tuple(tint)
    )
    target.blit(sprite, sprite.get_rect(center=nozzle))


@cache
def _flame_sprite(length: int, tilt_steps: int, tint: tuple[int, int, int]) -> Surface:
    pivot_centered = _flame_canvas(length, tint)
    if tilt_steps == 0:
        return pivot_centered
    return rotozoom(pivot_centered, -tilt_steps * ANGLE_STEP_DEGREES, 1)


def _flame_canvas(length: int, tint: tuple[int, int, int]) -> Surface:
    """Flame hanging below the canvas center so rotating it pivots on the nozzle."""
    outer_half_width = (FLAME_HALF_WIDTH + GLOW_EXTRA_HALF_WIDTH) * (1 + BELLY_BULGE)
    width = round(outer_half_width * 2) + 2
    detail = SUPERSAMPLE * RENDER_SCALE
    big = Surface((width * detail, 2 * length * detail), SRCALPHA)
    for layer in LAYERS:
        _draw_layer(big, layer, length, tint, detail)
    return smoothscale(big, (width * RENDER_SCALE, 2 * length * RENDER_SCALE))


def _draw_layer(
    canvas: Surface,
    layer: tuple[float, float, int, float],
    length: int,
    tint: tuple[int, int, int],
    detail: int,
) -> None:
    length_share, width_share, peak_alpha, whiteness = layer
    center_x = canvas.get_width() / 2
    center_y = canvas.get_height() // 2
    color = Color(*tint).lerp("#ffffff", whiteness)
    layer_rows = round(length * length_share * detail)
    for row in range(-TOP_OVERLAP * detail, layer_rows):
        progress = max(row, 0) / layer_rows
        row_half = _row_half_width(width_share, progress, detail)
        color.a = round(peak_alpha * (1 - progress**3))
        rect(
            canvas,
            color,
            (round(center_x - row_half), center_y + row, round(row_half * 2), 1),
        )


def _row_half_width(width_share: float, progress: float, detail: int) -> float:
    """Half width of the flame at this point, bulging near the nozzle."""
    belly = 1 + BELLY_BULGE * exp(-(((progress - BELLY_POSITION) / BELLY_SPREAD) ** 2))
    half_width = FLAME_HALF_WIDTH * width_share * detail
    return half_width * belly * (1 - progress) ** TIP_SHAPE_EXPONENT
