"""Surface helpers."""

from pygame import Surface
from pygame.transform import smoothscale


def scaled_to_cover(artwork: Surface, size: tuple[int, int]) -> Surface:
    """Scale artwork, keeping its aspect ratio, until it covers the whole size."""
    scale = max(size[0] / artwork.get_width(), size[1] / artwork.get_height())
    scaled_size = (
        round(artwork.get_width() * scale),
        round(artwork.get_height() * scale),
    )
    return smoothscale(artwork, scaled_size)
