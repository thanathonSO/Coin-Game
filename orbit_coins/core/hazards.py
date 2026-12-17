"""Timed hazard events: their phases and settings."""

from dataclasses import dataclass
from enum import Enum, auto
from random import choice, uniform

from orbit_coins.core.coin import FallingCoin
from orbit_coins.core.spawner import (
    HazardContext,
    HazardSpawner,
    RowGap,
)

WARNING_SECONDS = 1.6
CALM_SECONDS = (24.0, 38.0)


class HazardKind(Enum):
    """Which hazard it is."""

    STORM = auto()
    SWEEP = auto()


class HazardPhase(Enum):
    """Stage of the hazard cycle."""

    CALM = auto()
    WARNING = auto()
    ACTIVE = auto()


@dataclass(frozen=True)
class HazardSpec:
    """Fixed settings of one kind of hazard."""

    title: str
    hint: str
    clear_name: str
    active_seconds: float
    gold_factor: int
    clear_points: int
    start_sound: str


HAZARD_SPECS = {
    HazardKind.STORM: HazardSpec(
        title="DECOY STORM!",
        hint="Gold coins x3 - dodge the red ones",
        clear_name="Storm",
        active_seconds=6.0,
        gold_factor=3,
        clear_points=15,
        start_sound="storm_start",
    ),
    HazardKind.SWEEP: HazardSpec(
        title="COMET SWEEP!",
        hint="Follow the gap in each wave",
        clear_name="Sweep",
        active_seconds=6.5,
        gold_factor=1,
        clear_points=25,
        start_sound="sweep_start",
    ),
}


class HazardEvent:
    """A telegraphed burst of extra decoys that always leaves the gold lane open."""

    def __init__(self, spawn_y: int, lanes: tuple[int, ...]) -> None:
        self.spawner = HazardSpawner(spawn_y, lanes)
        self.last_kind: HazardKind | None = None
        self.reset()

    def reset(self) -> None:
        """Return to calm and pick a new countdown."""
        self.phase = HazardPhase.CALM
        self.kind = choice(list(HazardKind))
        self.seconds_left = 0.0
        self.was_hit = False
        self.spawner.reset()
        self._calm_seconds_left = uniform(*CALM_SECONDS)

    @property
    def spec(self) -> HazardSpec:
        """Settings of the current hazard."""
        return HAZARD_SPECS[self.kind]

    @property
    def is_warning(self) -> bool:
        """Whether the warning is showing."""
        return self.phase is HazardPhase.WARNING

    @property
    def is_active(self) -> bool:
        """Whether decoys are being released."""
        return self.phase is HazardPhase.ACTIVE

    @property
    def progress(self) -> float:
        """Share of the current warning or active time gone by."""
        total = WARNING_SECONDS if self.is_warning else self.spec.active_seconds
        return 1 - self.seconds_left / total

    @property
    def gold_factor(self) -> int:
        """Point multiplier for gold coins."""
        return self.spec.gold_factor if self.is_active else 1

    @property
    def decoys(self) -> list[FallingCoin]:
        """Decoys released by the hazard."""
        return self.spawner.decoys

    @property
    def next_gap(self) -> RowGap | None:
        """Safe gap of the oldest sweep wave still marked."""
        return self.spawner.row_gaps[0] if self.spawner.row_gaps else None

    def remove_decoy(self, decoy: FallingCoin, *, hit_player: bool) -> None:
        """Remove a decoy, remembering whether it hit the ship."""
        self.was_hit = self.was_hit or hit_player
        self.decoys.remove(decoy)

    def tick_calm(self, delta_seconds: float, *, can_start: bool) -> bool:
        """Count down quiet play and report whether a warning has just begun."""
        if self.phase is not HazardPhase.CALM or not can_start:
            return False
        self._calm_seconds_left -= delta_seconds
        if self._calm_seconds_left > 0:
            return False
        self.kind = self._pick_kind()
        self.phase = HazardPhase.WARNING
        self.seconds_left = WARNING_SECONDS
        self.was_hit = False
        return True

    def update(self, delta_seconds: float, context: HazardContext) -> bool:
        """Advance the event and report whether it just ended."""
        self.spawner.advance(delta_seconds)
        if self.phase is HazardPhase.CALM:
            return False
        self.seconds_left -= delta_seconds
        if self.is_warning and self.seconds_left <= 0:
            self.phase = HazardPhase.ACTIVE
            self.seconds_left = self.spec.active_seconds
            self.spawner.restart_countdown()
        if not self.is_active:
            return False
        if self.kind is HazardKind.STORM:
            self.spawner.spawn_storm(delta_seconds, context)
        else:
            self.spawner.spawn_sweep(delta_seconds, context)
        if self.seconds_left > 0:
            return False
        self.phase = HazardPhase.CALM
        self.last_kind = self.kind
        self._calm_seconds_left = uniform(*CALM_SECONDS)
        return True

    def _pick_kind(self) -> HazardKind:
        others = [kind for kind in HazardKind if kind is not self.last_kind]
        return choice(others)
