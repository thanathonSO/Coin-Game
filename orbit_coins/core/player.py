"""Movement of the player's ship."""

from math import copysign

from pgzero.actor import Actor

from orbit_coins.config import PLAYFIELD_BOTTOM, WINDOW_WIDTH

PLAYER_SPEED_PIXELS_PER_SECOND = 650
PLAYER_ACCELERATION = 6900
PLAYER_BRAKING = 9600
PLAYER_BOTTOM_MARGIN = 24


class Player:
    """The ship and its horizontal velocity."""

    def __init__(self) -> None:
        self.actor = Actor("alien")
        self.velocity_x = 0.0
        self.previous_x = 0.0

    def reset(self) -> None:
        """Stop the ship at the bottom center."""
        self.velocity_x = 0.0
        self.actor.midbottom = (
            WINDOW_WIDTH // 2,
            PLAYFIELD_BOTTOM - PLAYER_BOTTOM_MARGIN,
        )
        self.previous_x = self.actor.x

    def move(self, delta_seconds: float, moving_left: bool, moving_right: bool) -> None:
        """Accelerate or brake and stay inside the window."""
        self.previous_x = self.actor.x
        horizontal_direction = int(moving_right) - int(moving_left)
        target_speed = horizontal_direction * PLAYER_SPEED_PIXELS_PER_SECOND
        speed_difference = target_speed - self.velocity_x
        acceleration = (
            PLAYER_BRAKING
            if target_speed == 0 or target_speed * self.velocity_x < 0
            else PLAYER_ACCELERATION
        )
        self.velocity_x += copysign(
            min(abs(speed_difference), acceleration * delta_seconds), speed_difference
        )
        next_x = self.actor.x + self.velocity_x * delta_seconds
        half_width = self.actor.width // 2
        bounded_x = max(half_width, min(next_x, WINDOW_WIDTH - half_width))
        self.actor.x = bounded_x
        if bounded_x != next_x:
            self.velocity_x = 0.0
