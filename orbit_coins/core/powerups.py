"""Magnet and shield pickups: when they fall, and what they do while active."""

from dataclasses import dataclass
from enum import Enum
from random import choice, random, uniform

from orbit_coins.core.coin import FallingCoin

START_LEVEL = 2
FIRST_DROP_SECONDS = (10.0, 16.0)
DROP_GAP_SECONDS = (16.0, 26.0)
REPEAT_KIND_CHANCE = 0.3
ITEM_GRAVITY_FACTOR = 0.72
MAGNET_SECONDS = 7.0
SHIELD_SECONDS = 15.0
MAGNET_REACH = 170
MAGNET_PULL_SPEED = 240
MAGNET_START_HEIGHT = 90


class PowerKind(Enum):
    """Which pickup is falling or active. The value names its sprite."""

    MAGNET = "power_magnet"
    SHIELD = "power_shield"


@dataclass
class ActivePowers:
    """Seconds left on each power. Zero means it is off."""

    magnet_seconds_left: float = 0.0
    shield_seconds_left: float = 0.0


class PowerUps:
    """The one falling pickup and the powers it gives."""

    def __init__(self, spawn_y: int) -> None:
        # The bonus coin sprite gives the pickup the same catch box as a coin.
        self.item = FallingCoin("bonus_coin", spawn_y)
        self.reset()

    def reset(self) -> None:
        """Clear the pickup and every power for a new round."""
        self.is_falling = False
        self.kind = PowerKind.MAGNET
        self.active = ActivePowers()
        self._drop_countdown = uniform(*FIRST_DROP_SECONDS)

    @property
    def has_magnet(self) -> bool:
        """Whether gold is being pulled toward the ship."""
        return self.active.magnet_seconds_left > 0

    @property
    def has_shield(self) -> bool:
        """Whether the next decoy hit will be blocked."""
        return self.active.shield_seconds_left > 0

    @property
    def is_idle(self) -> bool:
        """No pickup falling and no power running."""
        return not (self.is_falling or self.has_magnet or self.has_shield)

    def tick(self, delta_seconds: float, *, can_drop: bool) -> bool:
        """Run the power timers. True when a new pickup should be dropped."""
        self.active.magnet_seconds_left = max(
            0.0, self.active.magnet_seconds_left - delta_seconds
        )
        self.active.shield_seconds_left = max(
            0.0, self.active.shield_seconds_left - delta_seconds
        )
        if not (can_drop and self.is_idle):
            return False
        self._drop_countdown -= delta_seconds
        return self._drop_countdown <= 0

    def drop(self, lane_x: int, gravity: float) -> None:
        """Release a pickup, usually the other kind than last time."""
        others = [kind for kind in PowerKind if kind is not self.kind]
        if random() >= REPEAT_KIND_CHANCE:
            self.kind = choice(others)
        self.item.queue_drop(lane_x, 0.0, gravity * ITEM_GRAVITY_FACTOR)
        self.is_falling = True
        self._drop_countdown = uniform(*DROP_GAP_SECONDS)

    def collect(self) -> PowerKind:
        """Turn on the power of the pickup the ship just touched."""
        self.is_falling = False
        if self.kind is PowerKind.MAGNET:
            self.active.magnet_seconds_left = MAGNET_SECONDS
        else:
            self.active.shield_seconds_left = SHIELD_SECONDS
        return self.kind

    def absorb_hit(self) -> bool:
        """Use up the shield on a decoy hit. True if the hit was blocked."""
        if not self.has_shield:
            return False
        self.active.shield_seconds_left = 0.0
        return True

    def pull(self, coin: FallingCoin, ship_x: float, delta_seconds: float) -> None:
        """Slide a falling coin sideways toward the ship while the magnet runs."""
        if not (self.has_magnet and coin.is_released) or coin.horizontal_drift:
            return
        if coin.actor.y < MAGNET_START_HEIGHT:
            return
        gap = ship_x - coin.actor.x
        if abs(gap) > MAGNET_REACH:
            return
        step = min(abs(gap), MAGNET_PULL_SPEED * delta_seconds)
        coin.actor.x += step if gap > 0 else -step
