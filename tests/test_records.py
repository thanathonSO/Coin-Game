import sys

from orbit_coins.services.records import load_best_score, save_best_score


def test_packaged_game_keeps_best_score_in_user_data(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))

    assert load_best_score() == 0
    save_best_score(420)

    assert load_best_score() == 420
    assert (tmp_path / "OrbitCoins" / "best_score.json").is_file()


def test_stat_records_live_beside_the_best_score(_round_records):
    from orbit_coins.services.records import load_stat_records, save_stat_records

    save_best_score(90)
    save_stat_records({"level": 4, "combo": 12})

    assert load_best_score() == 90
    assert load_stat_records() == {"level": 4, "gold": 0, "perfect": 0, "combo": 12}


def test_old_or_broken_record_files_still_load(_round_records):
    from orbit_coins.services.records import load_stat_records

    _round_records.write_text('{"best_score": 15}')
    assert load_best_score() == 15
    assert load_stat_records()["level"] == 0

    _round_records.write_text("[1, 2]")
    assert load_best_score() == 0
