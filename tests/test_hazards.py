import random

import pytest

from orbit_coins.config import COIN_SPAWN_Y, DROP_LANES
from orbit_coins.core.hazards import HazardEvent, HazardKind, HazardPhase
from orbit_coins.core.spawner import HazardContext, HazardSpawner

GOLD_LANE = DROP_LANES[4]
SWEEP_CONTEXT = HazardContext(GOLD_LANE, level=7, gravity=640, lane_spacing=74)
pytestmark = pytest.mark.usefixtures("_game_assets")


@pytest.mark.parametrize(
    ("previous", "incoming", "duration"),
    [
        (HazardKind.STORM, HazardKind.SWEEP, 6.5),
        (HazardKind.SWEEP, HazardKind.STORM, 6),
    ],
)
def test_events_warn_before_spawning_and_stop_at_their_duration(
    previous, incoming, duration
):
    hazard = HazardEvent(COIN_SPAWN_Y, DROP_LANES)
    hazard.last_kind = previous
    assert hazard.tick_calm(40, can_start=True)
    assert hazard.is_warning
    assert hazard.kind is incoming
    assert not hazard.update(1.5, SWEEP_CONTEXT)
    assert hazard.is_warning
    assert not hazard.decoys

    assert not hazard.update(0.11, SWEEP_CONTEXT)
    assert hazard.is_active
    assert hazard.seconds_left == duration
    assert hazard.decoys

    assert not hazard.update(duration - 0.1, SWEEP_CONTEXT)
    assert hazard.is_active
    assert hazard.update(0.11, SWEEP_CONTEXT)
    assert hazard.phase is HazardPhase.CALM
    assert hazard.gold_factor == 1


@pytest.fixture
def seeded_sweep(monkeypatch):
    def make_spawner(seed):
        rng = random.Random(seed)
        monkeypatch.setattr("orbit_coins.core.spawner.choice", rng.choice)
        return HazardSpawner(COIN_SPAWN_Y, DROP_LANES)

    return make_spawner


@pytest.mark.parametrize("seed", [0, 7, 29])
def test_comet_sweep_leaves_a_gap_and_changes_direction(seeded_sweep, seed):
    spawner = seeded_sweep(seed)
    spawner.spawn_sweep(1 / 120, SWEEP_CONTEXT)
    first_wave = tuple(spawner.decoys)
    occupied = {comet.landing_x for comet in first_wave}
    assert occupied
    assert GOLD_LANE not in occupied
    assert len(set(DROP_LANES) - occupied) == 2
    assert spawner.latest_wave.direction == 1

    spawner.advance(2)
    assert all(comet.actor.x == comet.landing_x for comet in first_wave)

    spawner.spawn_sweep(2, SWEEP_CONTEXT)
    second_wave = spawner.decoys[len(first_wave) :]
    assert second_wave
    assert spawner.latest_wave.direction == -1
    assert GOLD_LANE not in {comet.landing_x for comet in second_wave}
