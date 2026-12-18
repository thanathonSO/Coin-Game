"""Placement of falling coins and ordinary decoys."""

from math import sqrt
from random import choice, random, uniform

from pgzero.actor import Actor

from orbit_coins.config import COIN_LANDING_Y, COIN_SPAWN_Y, DROP_LANES
from orbit_coins.core.coin import FallingCoin
from orbit_coins.core.levels import LevelRules
from orbit_coins.core.player import PLAYER_SPEED_PIXELS_PER_SECOND

BONUS_REACH_SHARE = 0.7
RAINBOW_GRAVITY_FACTOR = 1.2
REACTION_ALLOWANCE_SECONDS = 0.34
DECOY_STAGGER_SECONDS = 0.26
DECOY_GRAVITY_SPREAD = (0.87, 1.13)


class DropField:
    """The coins and ordinary decoys, and where each one is released from."""

    def __init__(self) -> None:
        self.gold_coin = FallingCoin("coins", COIN_SPAWN_Y)
        self.bonus_coin = FallingCoin("bonus_coin", COIN_SPAWN_Y)
        self.decoys: list[FallingCoin] = []
        self.is_bonus_falling = False
        self.is_rainbow_falling = False

    def reset(self) -> None:
        """Clear the decoys and the bonus coin for a new round."""
        self.decoys = []
        self.clear_bonus()

    def clear_bonus(self) -> None:
        """Forget the bonus coin that was falling."""
        self.is_bonus_falling = False
        self.is_rainbow_falling = False

    def queue_gold(
        self, rules: LevelRules, player: Actor, other_coins: list[FallingCoin]
    ) -> None:
        """Drop the next gold coin, sometimes with a bonus coin."""
        lanes = _open_lanes(other_coins, rules.lane_spacing) or list(DROP_LANES)
        spawn_x = _choose_gold_lane(
            lanes, player.x, self._gold_reach(rules, player), rules
        )
        gold_delay = uniform(*rules.drop_delay_seconds)
        self.gold_coin.queue_drop(spawn_x, gold_delay, rules.gravity)
        if not self.is_bonus_falling and random() < rules.bonus.chance:
            self._queue_bonus(rules, spawn_x, gold_delay)

    def add_decoys(self, rules: LevelRules) -> None:
        """Add decoys until the level has its full number."""
        while len(self.decoys) < rules.decoy_count:
            decoy = FallingCoin("fake_coin", COIN_SPAWN_Y)
            stagger = DECOY_STAGGER_SECONDS if self.decoys else 0.0
            self._queue_decoy(rules, decoy, stagger)
            self.decoys.append(decoy)

    def recycle_decoy(self, rules: LevelRules, decoy: FallingCoin) -> None:
        """Drop a decoy again, or remove it if there are too many."""
        if len(self.decoys) > rules.decoy_count:
            self.decoys.remove(decoy)
        else:
            self._queue_decoy(rules, decoy)

    def _gold_reach(self, rules: LevelRules, player: Actor) -> float:
        """How far the ship can travel between seeing the coin and the last catch."""
        half_coin_height = self.gold_coin.actor.height / 2
        entry_time = sqrt(2 * (-half_coin_height - COIN_SPAWN_Y) / rules.gravity)
        last_catch_y = min(
            player.bottom + half_coin_height, COIN_LANDING_Y - half_coin_height
        )
        last_catch_time = sqrt(2 * (last_catch_y - COIN_SPAWN_Y) / rules.gravity)
        # Leave reaction time after the coin first becomes visible.
        travel_budget = last_catch_time - entry_time - REACTION_ALLOWANCE_SECONDS
        return max(0.0, travel_budget) * PLAYER_SPEED_PIXELS_PER_SECOND

    def _queue_bonus(
        self, rules: LevelRules, gold_x: int, gold_delay_seconds: float
    ) -> None:
        reach = PLAYER_SPEED_PIXELS_PER_SECOND * rules.bonus.lag_seconds
        lanes = [
            lane
            for lane in DROP_LANES
            if rules.lane_spacing <= abs(lane - gold_x) <= reach * BONUS_REACH_SHARE
        ]
        if not lanes:
            return
        self.is_rainbow_falling = random() < rules.bonus.rainbow_share
        gravity = rules.gravity * (
            RAINBOW_GRAVITY_FACTOR if self.is_rainbow_falling else 1.0
        )
        self.bonus_coin.queue_drop(
            choice(lanes), gold_delay_seconds + rules.bonus.lag_seconds, gravity
        )
        self.is_bonus_falling = True

    def _queue_decoy(
        self, rules: LevelRules, decoy: FallingCoin, stagger_seconds: float = 0.0
    ) -> None:
        other_coins = [
            self.gold_coin,
            *(coin for coin in self.decoys if coin is not decoy),
        ]
        decoy.queue_drop(
            choice(_open_lanes(other_coins, rules.lane_spacing)),
            uniform(*rules.drop_delay_seconds) + stagger_seconds,
            rules.gravity * uniform(*DECOY_GRAVITY_SPREAD),
        )


def _open_lanes(other_coins: list[FallingCoin], spacing: int) -> list[int]:
    return [
        lane
        for lane in DROP_LANES
        if all(abs(lane - coin.landing_x) >= spacing for coin in other_coins)
    ]


def _choose_gold_lane(
    lanes: list[int], player_x: float, reach: float, rules: LevelRules
) -> int:
    """Prefer a reachable lane far enough away that the ship has to move."""

    def distance(lane: int) -> float:
        return abs(lane - player_x)

    reachable = [lane for lane in lanes if distance(lane) <= reach]
    if not reachable:
        return min(lanes, key=distance)
    preferred = rules.preferred_gold_distance
    challenging = [lane for lane in reachable if distance(lane) >= preferred]
    if challenging:
        return choice(challenging)
    return max(reachable, key=distance)
