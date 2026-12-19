"""Numbers that describe the progress of a round."""

from dataclasses import dataclass, field

from orbit_coins.core.combo import ComboTracker

MAX_LIVES = 5


@dataclass
class ScoreBoard:
    """Current and best score."""

    best_score: int
    score: int = 0
    previous_best_score: int = 0

    @property
    def is_new_best(self) -> bool:
        """Whether this round beat the earlier best score."""
        return self.best_score > self.previous_best_score

    def start_round(self) -> None:
        """Zero the score and remember the best to beat."""
        self.score = 0
        self.previous_best_score = self.best_score

    def award(self, points: int) -> None:
        """Add points and raise the best score if passed."""
        self.score += points
        self.best_score = max(self.best_score, self.score)


@dataclass
class RoundStats:
    """Lives, catches and combo of one round."""

    lives: int = MAX_LIVES
    gold_coins_caught: int = 0
    perfect_catches: int = 0
    unbroken_catches: int = 0
    near_misses: int = 0
    frenzy_charge: int = 0
    combo: ComboTracker = field(default_factory=ComboTracker)


@dataclass
class RoundTimers:
    """Clocks and countdowns of one round."""

    ready_seconds: float
    last_decoy_land_sound_seconds: float
    last_near_miss_sound_seconds: float
    elapsed_seconds: float = 0.0
    game_over_age_seconds: float = 0.0
    level_banner_seconds: float = 0.0
    frenzy_seconds_left: float = 0.0
    frenzy_started_at_seconds: float = 0.0
