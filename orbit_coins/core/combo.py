"""Catch streak and the score multiplier it earns."""

from bisect import bisect_right

TIER_START_STREAKS = (0, 3, 6, 10, 15)
MAX_MULTIPLIER = len(TIER_START_STREAKS)


class ComboTracker:
    """Track consecutive catches."""

    def __init__(self) -> None:
        self.streak = 0
        self.best_streak = 0

    @property
    def multiplier(self) -> int:
        """Score multiplier of the current streak."""
        return bisect_right(TIER_START_STREAKS, self.streak)

    @property
    def tier_progress(self) -> float:
        """Share of the way to the next multiplier."""
        if self.multiplier == MAX_MULTIPLIER:
            return 1.0
        tier_start = TIER_START_STREAKS[self.multiplier - 1]
        next_tier_start = TIER_START_STREAKS[self.multiplier]
        return (self.streak - tier_start) / (next_tier_start - tier_start)

    def extend(self) -> bool:
        """Count one more catch and report whether the multiplier went up."""
        previous_multiplier = self.multiplier
        self.streak += 1
        self.best_streak = max(self.best_streak, self.streak)
        return self.multiplier > previous_multiplier

    def reset(self) -> None:
        """Lose the whole streak."""
        self.streak = 0

    def drop_one_tier(self) -> None:
        """Fall back to the start of the previous tier."""
        tier_index = self.multiplier - 1
        self.streak = TIER_START_STREAKS[tier_index - 1] if tier_index > 0 else 0
