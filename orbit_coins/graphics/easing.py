"""Small math helpers for animation."""


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    """Limit a value to a range."""
    return max(low, min(high, value))


def smoothstep(progress: float) -> float:
    """Ease from 0 to 1 with a soft start and end."""
    progress = clamp(progress)
    return progress * progress * (3 - 2 * progress)
