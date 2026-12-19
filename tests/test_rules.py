import pytest

from orbit_coins.core.combo import ComboTracker
from orbit_coins.core.levels import level_for_gold


@pytest.mark.parametrize(
    ("gold", "level"),
    [(0, 1), (5, 1), (6, 2), (12, 2), (13, 3), (29, 4), (30, 5), (40, 6), (51, 7)],
)
def test_only_caught_gold_moves_the_level_threshold(gold, level):
    assert level_for_gold(gold) == level


@pytest.mark.parametrize(
    ("catches", "multiplier"),
    [(2, 1), (3, 2), (6, 3), (10, 4), (15, 5), (20, 5)],
)
def test_combo_raises_multiplier_on_the_catch(catches, multiplier):
    combo = ComboTracker()
    for _ in range(catches):
        combo.extend()
    assert combo.multiplier == multiplier
    assert combo.best_streak == catches


def test_missing_gold_lowers_combo_one_tier_and_preserves_the_best_streak():
    combo = ComboTracker()
    for _ in range(8):
        combo.extend()
    combo.drop_one_tier()
    assert combo.multiplier == 2
    assert combo.best_streak == 8
