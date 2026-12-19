import sys

from orbit_coins.services.records import load_best_score, save_best_score


def test_packaged_game_keeps_best_score_in_user_data(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))

    assert load_best_score() == 0
    save_best_score(420)

    assert load_best_score() == 420
    assert (tmp_path / "OrbitCoins" / "best_score.json").is_file()
