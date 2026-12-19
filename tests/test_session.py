import pytest
from pgzero.keyboard import keys

from orbit_coins.config import COIN_LANDING_Y, DROP_LANES
from orbit_coins.services.records import load_best_score


def advance(session, frames):
    for _ in range(frames):
        session.update(1 / 60, False, False)


@pytest.mark.usefixtures("_game_assets")
def test_play_pause_finish_and_retry_a_round(_round_records):
    from orbit_coins.screens.session import OrbitSession, Scene

    session = OrbitSession()
    assert session.scene is Scene.HOME
    session.key_down(keys.RETURN)
    advance(session, 12)
    assert session.scene is Scene.PLAYING
    assert session.game.stats.lives == 5

    session.key_down(keys.ESCAPE)
    assert session.scene is Scene.PAUSED
    ready_before_pause = session.game.timers.ready_seconds
    advance(session, 35)
    assert session.game.timers.ready_seconds == ready_before_pause

    session.key_down(keys.ESCAPE)
    advance(session, 120)
    assert session.scene is Scene.PLAYING
    assert session.game.timers.ready_seconds == 0

    game = session.game
    gold = game.drops.gold_coin
    gold.queue_drop(round(game.player.actor.x), 0, 400)
    gold.actor.y = game.player.actor.y
    advance(session, 1)
    assert game.scores.score == 2
    assert game.stats.gold_coins_caught == 1

    for remaining_lives in range(4, -1, -1):
        gold.queue_drop(DROP_LANES[0], 0, 400)
        gold.actor.bottom = COIN_LANDING_Y
        advance(session, 1)
        assert game.stats.lives == remaining_lives

    advance(session, 30)
    assert session.scene is Scene.PLAYING
    advance(session, 90)
    assert session.scene is Scene.RESULTS
    assert game.scores.score == 2
    assert _round_records.is_file()
    assert load_best_score() == 2

    session.key_down(keys.RETURN)
    advance(session, 12)
    assert session.scene is Scene.PLAYING
    assert (game.level, game.stats.lives, game.scores.score) == (1, 5, 0)
    assert game.stats.gold_coins_caught == 0
    assert game.stats.combo.multiplier == 1
    assert game.timers.ready_seconds > 0
    assert game.scores.best_score == 2


@pytest.mark.usefixtures("_game_assets")
def test_results_name_only_beaten_records_and_how_close_the_score_was(
    _round_records,
):
    from orbit_coins.core.game import CoinGame
    from orbit_coins.screens.results import best_score_hint
    from orbit_coins.services.records import save_best_score, save_stat_records

    save_best_score(40)
    save_stat_records({"level": 2, "gold": 50, "perfect": 1, "combo": 3})
    game = CoinGame()
    game.scores.award(35)
    game.stats.gold_coins_caught = 13
    game.stats.perfect_catches = 4
    game.stats.lives = 1
    gold = game.drops.gold_coin
    gold.queue_drop(DROP_LANES[0], 0, 400)
    gold.actor.bottom = COIN_LANDING_Y
    game.timers.ready_seconds = 0
    game.update(1 / 120, False, False)

    assert game.is_game_over
    assert set(game.broken_records) == {"level", "perfect"}
    hint_text, _ = best_score_hint(game)
    assert hint_text == "Only 5 points from your best!"
