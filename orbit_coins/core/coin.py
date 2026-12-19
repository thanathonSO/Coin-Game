"""A coin or decoy that falls under gravity."""

from pgzero.actor import Actor

COMET_ALIGN_Y = 285


class FallingCoin:
    """A sprite that waits for its release time and then falls."""

    def __init__(self, image_name: str, spawn_y: int) -> None:
        self.actor = Actor(image_name)
        self.spawn_y = spawn_y
        self.landing_x = 0
        self.horizontal_drift = 0
        self.vertical_speed = 0.0
        self.previous_x = 0.0
        self.previous_y = float(spawn_y)
        self.release_in_seconds = 0.0
        self.gravity_pixels_per_second_squared = 0.0
        self.passed_close = False

    @property
    def is_released(self) -> bool:
        """Whether the release delay has run out."""
        return self.release_in_seconds == 0.0

    def queue_drop(
        self,
        spawn_x: int,
        delay_seconds: float,
        gravity_pixels_per_second_squared: float,
        *,
        horizontal_drift: int = 0,
    ) -> None:
        """Move to the top of a lane and schedule the release."""
        self.landing_x = spawn_x
        self.horizontal_drift = horizontal_drift
        self.actor.pos = spawn_x - horizontal_drift, self.spawn_y
        self.previous_x = self.actor.x
        self.previous_y = float(self.spawn_y)
        self.vertical_speed = 0.0
        self.release_in_seconds = delay_seconds
        self.gravity_pixels_per_second_squared = gravity_pixels_per_second_squared
        self.passed_close = False

    def advance(self, delta_seconds: float) -> None:
        """Count down the delay, then fall for the remaining time."""
        self.previous_x, self.previous_y = self.actor.pos
        waiting_seconds = min(self.release_in_seconds, delta_seconds)
        self.release_in_seconds -= waiting_seconds
        fall_seconds = delta_seconds - waiting_seconds
        gravity = self.gravity_pixels_per_second_squared
        # Position uses the speed from the previous step, so move before accelerating.
        self.actor.y += (
            self.vertical_speed * fall_seconds + 0.5 * gravity * fall_seconds**2
        )
        self.vertical_speed += gravity * fall_seconds
        if self.horizontal_drift:
            remaining = max(
                0.0, (COMET_ALIGN_Y - self.actor.y) / (COMET_ALIGN_Y - self.spawn_y)
            )
            # Ease sideways movement to a stop before the coin reaches the ship.
            self.actor.x = self.landing_x - self.horizontal_drift * remaining**1.25
