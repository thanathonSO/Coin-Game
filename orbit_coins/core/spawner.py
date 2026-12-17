"""Release of the extra decoys during a hazard."""

from dataclasses import dataclass
from random import choice, uniform

from orbit_coins.core.coin import FallingCoin

START_LEVEL = 6
GRAVITY_SPREAD = (0.9, 1.1)
STORM_SLOWEST_SPAWN_SECONDS = 0.42
STORM_FASTEST_SPAWN_SECONDS = 0.26
STORM_SPAWN_SECONDS_PER_LEVEL = 0.016
SWEEP_SLOWEST_ROW_SECONDS = 1.9
SWEEP_FASTEST_ROW_SECONDS = 1.6
SWEEP_ROW_SECONDS_PER_LEVEL = 0.012
SWEEP_STEP_SECONDS = 0.09
SWEEP_GAP_SHIFTS = (-2, -1, 1, 2)
GAP_MARKER_SECONDS = 1.7


@dataclass
class RowGap:
    """Safe lane of one sweep wave."""

    lane_x: int
    age_seconds: float = 0.0


@dataclass(frozen=True)
class HazardContext:
    """What the spawner needs to know about the round."""

    gold_x: float
    level: int
    gravity: int
    lane_spacing: int


@dataclass
class SweepCursor:
    """Where the sweep gap is and which way the next wave runs."""

    gap_index: int
    row_direction: int = 1


class HazardSpawner:
    """Releases the extra decoys of a storm or a sweep, leaving the gold lane open."""

    def __init__(self, spawn_y: int, lanes: tuple[int, ...]) -> None:
        self.spawn_y = spawn_y
        self.lanes = lanes
        self.reset()

    def reset(self) -> None:
        """Remove all decoys and gap markers."""
        self.decoys: list[FallingCoin] = []
        self.row_gaps: list[RowGap] = []
        self._countdown = 0.0
        self._last_lane: int | None = None
        self._sweep = SweepCursor(gap_index=len(self.lanes) // 2)

    def restart_countdown(self) -> None:
        """Make the next spawn happen immediately."""
        self._countdown = 0.0

    def advance(self, delta_seconds: float) -> None:
        """Move the decoys and age the gap markers."""
        for decoy in self.decoys:
            decoy.advance(delta_seconds)
        for gap in self.row_gaps:
            gap.age_seconds += delta_seconds
        self.row_gaps = [
            gap for gap in self.row_gaps if gap.age_seconds < GAP_MARKER_SECONDS
        ]

    def spawn_storm(self, delta_seconds: float, context: HazardContext) -> None:
        """Release the storm decoys that are due."""
        self._countdown -= delta_seconds
        while self._countdown <= 0:
            self._spawn_storm_decoy(context)
            self._countdown += self._storm_interval(context.level)

    def spawn_sweep(self, delta_seconds: float, context: HazardContext) -> None:
        """Release the sweep waves that are due."""
        self._countdown -= delta_seconds
        while self._countdown <= 0:
            self._spawn_sweep_row(context)
            self._countdown += self._sweep_interval(context.level)

    def _storm_interval(self, level: int) -> float:
        base = max(
            STORM_FASTEST_SPAWN_SECONDS,
            STORM_SLOWEST_SPAWN_SECONDS
            - STORM_SPAWN_SECONDS_PER_LEVEL * (level - START_LEVEL),
        )
        return base * uniform(0.8, 1.2)

    def _sweep_interval(self, level: int) -> float:
        return max(
            SWEEP_FASTEST_ROW_SECONDS,
            SWEEP_SLOWEST_ROW_SECONDS
            - SWEEP_ROW_SECONDS_PER_LEVEL * (level - START_LEVEL),
        )

    def _spawn_storm_decoy(self, context: HazardContext) -> None:
        open_lanes = [
            lane
            for lane in self.lanes
            if abs(lane - context.gold_x) >= context.lane_spacing
            and lane != self._last_lane
        ]
        if not open_lanes:
            return
        self._last_lane = choice(open_lanes)
        gravity = context.gravity * uniform(*GRAVITY_SPREAD)
        self._queue_decoy(self._last_lane, 0.0, gravity)

    def _spawn_sweep_row(self, context: HazardContext) -> None:
        self._sweep.gap_index = self._next_gap_index()
        gap_x = self.lanes[self._sweep.gap_index]
        ordered_lanes = (
            self.lanes[::-1] if self._sweep.row_direction < 0 else self.lanes
        )
        for step, lane in enumerate(ordered_lanes):
            is_gold_lane = abs(lane - context.gold_x) < context.lane_spacing
            if lane != gap_x and not is_gold_lane:
                self._queue_decoy(lane, step * SWEEP_STEP_SECONDS, context.gravity)
        self.row_gaps.append(RowGap(gap_x))
        self._sweep.row_direction *= -1

    def _next_gap_index(self) -> int:
        candidates = [
            self._sweep.gap_index + shift
            for shift in SWEEP_GAP_SHIFTS
            if 0 <= self._sweep.gap_index + shift < len(self.lanes)
        ]
        return choice(candidates)

    def _queue_decoy(self, lane: int, delay_seconds: float, gravity: float) -> None:
        decoy = FallingCoin("fake_coin", self.spawn_y)
        decoy.queue_drop(lane, delay_seconds, gravity)
        self.decoys.append(decoy)
