import pytest

from orbit_coins.config import COIN_SPAWN_Y, DROP_LANES
from orbit_coins.core.coin import FallingCoin
from orbit_coins.core.events import CoinEvent
from orbit_coins.core.powerups import (
    MAGNET_REACH,
    MAGNET_SECONDS,
    SHIELD_SECONDS,
    PowerKind,
    PowerUps,
)

STEP = 1 / 120

pytestmark = pytest.mark.usefixtures("_game_assets", "_round_records")


@pytest.fixture
def powers():
    return PowerUps(COIN_SPAWN_Y)


def test_pickups_wait_until_the_drop_is_allowed_and_nothing_else_is_running(powers):
    assert not powers.tick(60, can_drop=False)
    assert powers.tick(60, can_drop=True)

    powers.drop(DROP_LANES[0], 400)
    assert powers.is_falling
    assert not powers.tick(60, can_drop=True)


def test_collecting_turns_on_the_matching_power(powers):
    powers.kind = PowerKind.SHIELD
    powers.drop(DROP_LANES[0], 400)
    kind = powers.collect()

    timer = (
        powers.active.magnet_seconds_left
        if kind is PowerKind.MAGNET
        else powers.active.shield_seconds_left
    )
    assert timer == (MAGNET_SECONDS if kind is PowerKind.MAGNET else SHIELD_SECONDS)
    assert not powers.is_falling


def test_shield_blocks_exactly_one_hit(powers):
    powers.active.shield_seconds_left = SHIELD_SECONDS

    assert powers.absorb_hit()
    assert not powers.absorb_hit()


def test_magnet_pulls_nearby_gold_toward_the_ship_but_not_far_away_gold(powers):
    powers.active.magnet_seconds_left = MAGNET_SECONDS
    near = FallingCoin("coins", COIN_SPAWN_Y)
    near.queue_drop(300, 0, 400)
    near.actor.y = 200
    far = FallingCoin("coins", COIN_SPAWN_Y)
    far.queue_drop(300 + MAGNET_REACH + 40, 0, 400)
    far.actor.y = 200

    powers.pull(near, 360, 0.1)
    powers.pull(far, 0, 0.1)

    assert 300 < near.actor.x <= 360
    assert far.actor.x == 300 + MAGNET_REACH + 40


def test_shield_saves_score_and_combo_from_a_decoy_in_a_round(_round_records):
    from orbit_coins.core.game import CoinGame

    game = CoinGame()
    game.timers.ready_seconds = 0
    for _ in range(4):
        game.stats.combo.extend()
    game.scores.award(10)
    game.powers.active.shield_seconds_left = SHIELD_SECONDS
    decoy = game.drops.decoys[0]
    decoy.queue_drop(round(game.player.actor.x), 0, 400)
    decoy.actor.center = game.player.actor.center

    game.update(STEP, False, False)

    assert game.scores.score == 10
    assert game.stats.combo.multiplier == 2
    assert not game.powers.has_shield
    assert any(item.event is CoinEvent.SHIELD_BLOCKED for item in game.feedback)


def test_catching_a_falling_pickup_in_a_round(_round_records):
    from orbit_coins.core.game import CoinGame

    game = CoinGame()
    game.timers.ready_seconds = 0
    game.stats.gold_coins_caught = 7
    game.powers.kind = PowerKind.SHIELD
    game.powers.drop(round(game.player.actor.x), 400)
    game.powers.kind = PowerKind.MAGNET
    game.powers.item.actor.center = game.player.actor.center

    game.update(STEP, False, False)

    assert game.powers.has_magnet
    assert any(item.event is CoinEvent.MAGNET_COLLECTED for item in game.feedback)
