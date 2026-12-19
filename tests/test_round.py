import pytest

from orbit_coins.config import COIN_LANDING_Y, DROP_LANES
from orbit_coins.core.events import CoinEvent
from orbit_coins.core.game import CoinGame
from orbit_coins.core.hazards import HazardKind, HazardPhase

STEP = 1 / 120


@pytest.fixture
def game(_game_assets, _round_records):
    game = CoinGame()
    game.timers.ready_seconds = 0
    return game


def place_at_ship(coin, ship, offset=0):
    coin.queue_drop(round(ship.x + offset), 0, 0)
    coin.actor.y = ship.y - 5
    return coin.actor.pos


def test_rainbow_catch_starts_frenzy_at_the_catch_position(game):
    game.drops.is_bonus_falling = True
    game.drops.is_rainbow_falling = True
    position = place_at_ship(game.drops.bonus_coin, game.player.actor, offset=12)

    game.update(STEP, False, False)

    event = next(
        item for item in game.feedback if item.event is CoinEvent.FRENZY_STARTED
    )
    assert event.position == position
    assert game.timers.frenzy_seconds_left == 5
    assert game.scores.score == 10
    assert game.stats.gold_coins_caught == 0


def test_second_rainbow_catch_extends_frenzy_without_restarting_its_edge_transition(
    game,
):
    game.drops.is_bonus_falling = True
    game.drops.is_rainbow_falling = True
    place_at_ship(game.drops.bonus_coin, game.player.actor)
    game.update(STEP, False, False)
    started_at = game.timers.frenzy_started_at_seconds

    for _ in range(60):
        game.update(STEP, False, False)

    game.drops.is_bonus_falling = True
    game.drops.is_rainbow_falling = True
    place_at_ship(game.drops.bonus_coin, game.player.actor)
    game.update(STEP, False, False)

    assert game.timers.frenzy_seconds_left == 5
    assert game.timers.frenzy_started_at_seconds == started_at


@pytest.mark.parametrize(
    ("frenzy_time", "storm_active", "points"),
    [(0, False, 2), (4, False, 4), (0, True, 6), (4, True, 6)],
)
def test_perfect_catch_with_storm_and_frenzy_uses_the_larger_multiplier(
    game, frenzy_time, storm_active, points
):
    game.timers.frenzy_seconds_left = frenzy_time
    if storm_active:
        game.hazard.kind = HazardKind.STORM
        game.hazard.phase = HazardPhase.ACTIVE
        game.hazard.seconds_left = 4
    place_at_ship(game.drops.gold_coin, game.player.actor)
    game.update(STEP, False, False)
    assert game.scores.score == points
    assert game.stats.perfect_catches == 1


@pytest.mark.parametrize(("gold_caught", "expected_lives"), [(0, 2), (30, 3)])
def test_missing_gold_costs_a_life_outside_bonus_rush(
    game, gold_caught, expected_lives
):
    game.stats.gold_coins_caught = gold_caught
    game.stats.lives = 3
    for _ in range(6):
        game.stats.combo.extend()
    game.stats.unbroken_catches = 6
    gold = game.drops.gold_coin
    gold.queue_drop(DROP_LANES[0], 0, 400)
    gold.actor.bottom = COIN_LANDING_Y

    game.update(STEP, False, False)

    assert game.stats.lives == expected_lives
    assert game.stats.combo.multiplier == 2
    assert game.stats.unbroken_catches == 0


def test_decoy_collision_takes_one_point_and_resets_combo(game):
    game.scores.score = 12
    for _ in range(6):
        game.stats.combo.extend()
    game.stats.unbroken_catches = 6
    place_at_ship(game.drops.decoys[0], game.player.actor)

    game.update(STEP, False, False)

    assert game.scores.score == 11
    assert game.stats.combo.multiplier == 1
    assert game.stats.unbroken_catches == 0
    assert game.stats.lives == 5


def test_reaching_a_new_level_restores_one_life(game):
    game.stats.gold_coins_caught = 5
    game.stats.lives = 2
    place_at_ship(game.drops.gold_coin, game.player.actor)

    game.update(STEP, False, False)

    assert game.level == 2
    assert game.stats.lives == 3


@pytest.mark.parametrize("starting_lives", [3, 5])
def test_tenth_consecutive_catch_restores_a_life_up_to_five(game, starting_lives):
    game.stats.gold_coins_caught = 21
    game.stats.lives = starting_lives

    for catch_number in range(1, 11):
        game.drops.is_bonus_falling = True
        place_at_ship(game.drops.bonus_coin, game.player.actor)
        game.update(STEP, False, False)
        if catch_number == 9:
            assert game.stats.lives == starting_lives

    assert game.stats.unbroken_catches == 10
    assert game.stats.lives == min(starting_lives + 1, 5)


@pytest.mark.parametrize(
    ("kind", "hit", "points"),
    [
        (HazardKind.STORM, False, 15),
        (HazardKind.SWEEP, False, 25),
        (HazardKind.STORM, True, -1),
        (HazardKind.SWEEP, True, -1),
    ],
)
def test_only_dodging_hazard_objects_earns_the_clear_bonus(game, kind, hit, points):
    game.hazard.kind = kind
    game.hazard.phase = HazardPhase.ACTIVE
    game.hazard.seconds_left = 0.04
    game.update(STEP, False, False)
    if hit:
        place_at_ship(game.hazard.decoys[0], game.player.actor)

    for _ in range(6):
        game.update(STEP, False, False)

    assert game.hazard.phase is HazardPhase.CALM
    assert game.scores.score == points


def drop_decoy_beside_ship(game, gap):
    decoy = game.drops.decoys[0]
    ship = game.player.actor
    decoy.queue_drop(0, 0, 400)
    decoy.actor.left = ship.right + gap
    decoy.actor.bottom = ship.bottom - 2
    game.update(STEP, False, False)
    decoy.actor.bottom = COIN_LANDING_Y
    game.update(STEP, False, False)


def test_dodging_a_decoy_by_a_hair_pays_a_near_miss(game):
    drop_decoy_beside_ship(game, gap=6)

    assert game.stats.near_misses == 1
    assert game.scores.score == 1
    assert any(item.event is CoinEvent.NEAR_MISS for item in game.feedback)


def test_a_decoy_far_from_the_ship_is_not_a_near_miss(game):
    drop_decoy_beside_ship(game, gap=60)

    assert game.stats.near_misses == 0
    assert game.scores.score == 0


def reach_top_combo(game):
    for _ in range(15):
        game.stats.combo.extend()


def test_catches_at_top_combo_fill_the_gauge_and_start_frenzy(game):
    reach_top_combo(game)
    for _ in range(9):
        game.stats.combo.extend()
        assert not game._charge_frenzy(1)
    assert game.frenzy_charge_share == 0.9

    assert game._charge_frenzy(1)
    assert game.is_frenzy
    assert game.stats.frenzy_charge == 0
    assert any(item.label == "Combo Frenzy!" for item in game.feedback)


def test_gauge_only_fills_at_top_combo_and_empties_when_combo_breaks(game):
    assert not game._charge_frenzy(1)
    assert game.stats.frenzy_charge == 0

    reach_top_combo(game)
    game._charge_frenzy(4)
    game._break_combo(one_tier_only=True)

    assert game.stats.frenzy_charge == 0
