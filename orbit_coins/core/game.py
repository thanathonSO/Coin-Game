"""Rules of one round: scoring, lives, combo, frenzy and hazards."""

from random import choice

from orbit_coins.config import COIN_LANDING_Y, COIN_SPAWN_Y, DROP_LANES
from orbit_coins.core.coin import FallingCoin
from orbit_coins.core.combo import MAX_MULTIPLIER
from orbit_coins.core.events import FEEDBACK_DURATION_SECONDS, CoinEvent, CoinFeedback
from orbit_coins.core.falling import DropField
from orbit_coins.core.hazards import HazardEvent
from orbit_coins.core.levels import (
    LevelRules,
    build_level_rules,
    level_for_gold,
    level_start_gold,
)
from orbit_coins.core.player import Player
from orbit_coins.core.powerups import START_LEVEL as POWER_START_LEVEL
from orbit_coins.core.powerups import PowerKind, PowerUps
from orbit_coins.core.round_state import MAX_LIVES, RoundStats, RoundTimers, ScoreBoard
from orbit_coins.core.spawner import START_LEVEL as HAZARD_START_LEVEL
from orbit_coins.core.spawner import HazardContext
from orbit_coins.services.audio import play_sound
from orbit_coins.services.records import (
    load_best_score,
    load_stat_records,
    save_best_score,
    save_stat_records,
)

LIFE_REWARD_STREAK = 10
PERFECT_CATCH_RADIUS = 14
PERFECT_CATCH_BONUS = 2
GOLD_COIN_POINTS = 1
FAKE_COIN_PENALTY = 1
PHYSICS_STEP_SECONDS = 1 / 120
READY_DURATION_SECONDS = 1.65
SHIP_BREAKUP_DELAY_SECONDS = 0.15
SHIP_BREAKUP_DURATION_SECONDS = 1.0
LEVEL_BANNER_SECONDS = 2.35
CLOSE_CALL_HALF_WIDTH = 54
CLOSE_CALL_REACH = 150
CLOSE_CALL_BONUS = 3
MAX_PITCH_STEP = 7
BONUS_COIN_POINTS = 3
RAINBOW_COIN_POINTS = 10
FRENZY_SECONDS = 5.0
FRENZY_POINT_FACTOR = 2
DECOY_LAND_SOUND_GAP_SECONDS = 0.14
NEAR_MISS_GAP = 18
NEAR_MISS_POINTS = 1
NEAR_MISS_SOUND_GAP_SECONDS = 0.12
FRENZY_CHARGE_GOAL = 10


def _points_label(points: int, multiplier: int, *, is_perfect: bool = False) -> str:
    label = f"+{points}" if multiplier == 1 else f"+{points} x{multiplier}"
    return f"Perfect {label}" if is_perfect else label


def _catch_sound_name(leveled_up: bool, combo_boosted: bool, streak: int) -> str:
    if leveled_up:
        return "levelup"
    if combo_boosted:
        return "combo"
    pitch_step = min(streak - 1, MAX_PITCH_STEP)
    return "getcoin" if pitch_step == 0 else f"getcoin_rise_{pitch_step}"


class CoinGame:
    """State and rules of the game, with no drawing."""

    def __init__(self) -> None:
        self.player = Player()
        self.drops = DropField()
        self.hazard = HazardEvent(COIN_SPAWN_Y, DROP_LANES)
        self.powers = PowerUps(COIN_SPAWN_Y)
        self.scores = ScoreBoard(best_score=load_best_score())
        self.stat_records = load_stat_records()
        self.broken_records: tuple[str, ...] = ()
        self.start_new_round()

    @property
    def is_game_over(self) -> bool:
        """Whether every life is gone."""
        return self.stats.lives == 0

    @property
    def level(self) -> int:
        """Current level, based on gold coins caught."""
        return level_for_gold(self.stats.gold_coins_caught)

    @property
    def level_progress(self) -> float:
        """Share of the way to the next level."""
        level_start = level_start_gold(self.level)
        level_end = level_start_gold(self.level + 1)
        return (self.stats.gold_coins_caught - level_start) / (level_end - level_start)

    @property
    def rules(self) -> LevelRules:
        """Difficulty settings of the current level."""
        return build_level_rules(self.level)

    @property
    def all_decoys(self) -> list[FallingCoin]:
        """Ordinary decoys plus those of the active hazard."""
        return [*self.drops.decoys, *self.hazard.decoys]

    @property
    def is_frenzy(self) -> bool:
        """Whether rainbow frenzy is running."""
        return self.timers.frenzy_seconds_left > 0

    @property
    def frenzy_charge_share(self) -> float:
        """Share of the combo frenzy gauge that is filled."""
        return self.stats.frenzy_charge / FRENZY_CHARGE_GOAL

    @property
    def score_factor(self) -> int:
        """Point multiplier from frenzy or a hazard."""
        frenzy_factor = FRENZY_POINT_FACTOR if self.is_frenzy else 1
        return max(frenzy_factor, self.hazard.gold_factor)

    def start_new_round(self) -> None:
        """Reset everything except the best score."""
        self.scores.start_round()
        self.stats = RoundStats()
        self.timers = RoundTimers(
            ready_seconds=READY_DURATION_SECONDS,
            last_decoy_land_sound_seconds=-DECOY_LAND_SOUND_GAP_SECONDS,
            last_near_miss_sound_seconds=-NEAR_MISS_SOUND_GAP_SECONDS,
        )
        self.broken_records = ()
        self.hazard.reset()
        self.powers.reset()
        self.drops.reset()
        self.feedback: list[CoinFeedback] = []
        self.player.reset()
        self._queue_gold_drop()
        self.drops.add_decoys(self.rules)

    def update(
        self, delta_seconds: float, moving_left: bool, moving_right: bool
    ) -> None:
        """Advance the round by one physics step."""
        self._age_feedback(delta_seconds)
        if self.is_game_over:
            self._update_game_over(delta_seconds)
            return

        self.timers.elapsed_seconds += delta_seconds
        self.timers.level_banner_seconds = max(
            0.0, self.timers.level_banner_seconds - delta_seconds
        )
        self.player.move(delta_seconds, moving_left, moving_right)
        if self.timers.ready_seconds > 0:
            self.timers.ready_seconds = max(
                0.0, self.timers.ready_seconds - delta_seconds
            )
            return

        self.timers.frenzy_seconds_left = max(
            0.0, self.timers.frenzy_seconds_left - delta_seconds
        )
        self._update_drops(delta_seconds)
        if not self.is_game_over:
            self._update_powers(delta_seconds)
            self._update_hazard(delta_seconds)

    def _age_feedback(self, delta_seconds: float) -> None:
        for feedback in self.feedback:
            feedback.age_seconds += delta_seconds
        self.feedback = [
            item
            for item in self.feedback
            if item.age_seconds < FEEDBACK_DURATION_SECONDS
        ]

    def _update_game_over(self, delta_seconds: float) -> None:
        previous_age = self.timers.game_over_age_seconds
        self.timers.game_over_age_seconds += delta_seconds
        self.timers.elapsed_seconds += delta_seconds
        if (
            previous_age
            < SHIP_BREAKUP_DELAY_SECONDS
            <= self.timers.game_over_age_seconds
        ):
            play_sound("ship_break")

    def _update_drops(self, delta_seconds: float) -> None:
        self.drops.gold_coin.advance(delta_seconds)
        if self.drops.is_bonus_falling:
            self.drops.bonus_coin.advance(delta_seconds)
            self._check_bonus_coin()
        for decoy in self.drops.decoys:
            decoy.advance(delta_seconds)
        self._check_gold_coin()
        if self.is_game_over:
            return
        for decoy in list(self.drops.decoys):
            if self._resolve_decoy(decoy) is not None:
                self.drops.recycle_decoy(self.rules, decoy)

    def _update_powers(self, delta_seconds: float) -> None:
        powers = self.powers
        can_drop = (
            self.level >= POWER_START_LEVEL
            and not (self.hazard.is_active or self.hazard.is_warning)
            and not self.is_frenzy
        )
        if powers.tick(delta_seconds, can_drop=can_drop):
            powers.drop(self._open_power_lane(), self.rules.gravity)
        if powers.is_falling:
            powers.item.advance(delta_seconds)
            if self.player.actor.colliderect(powers.item.actor):
                self._collect_power()
            elif powers.item.actor.bottom >= COIN_LANDING_Y:
                powers.is_falling = False
        ship_x = self.player.actor.x
        powers.pull(self.drops.gold_coin, ship_x, delta_seconds)
        if self.drops.is_bonus_falling:
            powers.pull(self.drops.bonus_coin, ship_x, delta_seconds)

    def _open_power_lane(self) -> int:
        """A lane clear of the gold coin and the decoys."""
        spacing = self.rules.lane_spacing
        taken = [self.drops.gold_coin.landing_x] + [
            decoy.landing_x for decoy in self.all_decoys
        ]
        lanes = [
            lane
            for lane in DROP_LANES
            if all(abs(lane - other) >= spacing for other in taken)
        ]
        return choice(lanes or list(DROP_LANES))

    def _collect_power(self) -> None:
        kind = self.powers.collect()
        if kind is PowerKind.MAGNET:
            self._add_ship_feedback(CoinEvent.MAGNET_COLLECTED, "Magnet!")
        else:
            self._add_ship_feedback(CoinEvent.SHIELD_COLLECTED, "Shield!")
        play_sound("power_up")

    def _update_hazard(self, delta_seconds: float) -> None:
        rules = self.rules
        can_start = (
            self.level >= HAZARD_START_LEVEL
            and not rules.is_rush
            and self.timers.level_banner_seconds == 0
        )
        if self.hazard.tick_calm(delta_seconds, can_start=can_start):
            play_sound(self.hazard.spec.start_sound)
        context = HazardContext(
            self.drops.gold_coin.landing_x,
            self.level,
            rules.gravity,
            rules.lane_spacing,
            len(self.drops.decoys),
        )
        hazard_ended = self.hazard.update(delta_seconds, context)
        for decoy in list(self.hazard.decoys):
            outcome = self._resolve_decoy(decoy)
            if outcome is not None:
                hit_player = outcome is CoinEvent.FAKE_CAUGHT
                self.hazard.remove_decoy(decoy, hit_player=hit_player)
        if hazard_ended and not self.hazard.was_hit:
            self._reward_clean_hazard()

    def _reward_clean_hazard(self) -> None:
        spec = self.hazard.spec
        points = spec.clear_points * self.stats.combo.multiplier * self.score_factor
        self.scores.award(points)
        label = f"{spec.clear_name} cleared! +{points}"
        self._add_ship_feedback(CoinEvent.HAZARD_CLEARED, label)
        play_sound("hazard_clear")

    def _check_gold_coin(self) -> None:
        if not self.drops.gold_coin.is_released:
            return
        if self.player.actor.colliderect(self.drops.gold_coin.actor):
            self._catch_gold_coin()
        elif self.drops.gold_coin.actor.bottom >= COIN_LANDING_Y:
            self._miss_gold_coin()

    def _catch_gold_coin(self) -> None:
        previous_level = self.level
        multiplier_rose = self.stats.combo.extend()
        self.stats.unbroken_catches += 1
        is_perfect = self._is_perfect_catch()
        is_close_call = self._is_close_call()
        points = self._catch_points(is_perfect, is_close_call)
        self.scores.award(points)
        self.stats.gold_coins_caught += 1
        self.feedback.append(
            CoinFeedback(
                CoinEvent.GOLD_CAUGHT,
                self.drops.gold_coin.actor.pos,
                _points_label(
                    points, self.stats.combo.multiplier, is_perfect=is_perfect
                ),
                rainbow=self.is_frenzy,
            )
        )
        if is_perfect:
            self.stats.perfect_catches += 1
            self._add_ship_feedback(CoinEvent.PERFECT_CATCH, rainbow=self.is_frenzy)
        if is_close_call:
            self._add_ship_feedback(
                CoinEvent.CLOSE_CALL, "Close call!", rainbow=self.is_frenzy
            )
            play_sound("close_call")
        if multiplier_rose:
            self._add_ship_feedback(CoinEvent.COMBO_UP)
        life_restored = self._restore_life_on_streak_milestone()
        frenzy_started = self._charge_frenzy(2 if is_perfect else 1)
        self._queue_gold_drop()
        leveled_up = self.level > previous_level
        if leveled_up:
            self._start_new_level()
        if frenzy_started and not leveled_up:
            play_sound("rainbow")
            return
        play_sound(
            _catch_sound_name(
                leveled_up, multiplier_rose or life_restored, self.stats.combo.streak
            )
        )

    def _start_new_level(self) -> None:
        self.timers.level_banner_seconds = LEVEL_BANNER_SECONDS
        self.drops.add_decoys(self.rules)
        self._gain_life()

    def _is_perfect_catch(self) -> bool:
        offset = abs(self.drops.gold_coin.actor.x - self.player.actor.x)
        return offset <= PERFECT_CATCH_RADIUS

    def _is_close_call(self) -> bool:
        return any(
            decoy.is_released
            and abs(decoy.actor.x - self.player.actor.x) <= CLOSE_CALL_HALF_WIDTH
            and 0 < self.player.actor.y - decoy.actor.y <= CLOSE_CALL_REACH
            for decoy in self.all_decoys
        )

    def _catch_points(self, is_perfect: bool, is_close_call: bool) -> int:
        perfect_factor = PERFECT_CATCH_BONUS if is_perfect else 1
        close_call_points = CLOSE_CALL_BONUS if is_close_call else 0
        return (
            self.score_factor
            * self.stats.combo.multiplier
            * (GOLD_COIN_POINTS * perfect_factor + close_call_points)
        )

    def _miss_gold_coin(self) -> None:
        is_free_miss = self.rules.is_rush
        if not is_free_miss:
            self.stats.lives -= 1
        self._break_combo(one_tier_only=True)
        miss_position = (self.drops.gold_coin.actor.x, COIN_LANDING_Y)
        label = "Free miss" if is_free_miss else None
        self.feedback.append(CoinFeedback(CoinEvent.GOLD_MISSED, miss_position, label))
        if self.is_game_over:
            self._save_records()
            return
        play_sound("misscoin")
        self._queue_gold_drop()

    def _save_records(self) -> None:
        if self.scores.is_new_best:
            save_best_score(self.scores.best_score)
        round_stats = {
            "level": self.level,
            "gold": self.stats.gold_coins_caught,
            "perfect": self.stats.perfect_catches,
            "combo": self.stats.combo.best_streak,
        }
        self.broken_records = tuple(
            name
            for name, value in round_stats.items()
            if 0 < self.stat_records[name] < value
        )
        improved = {
            name: value
            for name, value in round_stats.items()
            if value > self.stat_records[name]
        }
        if improved:
            self.stat_records |= improved
            save_stat_records(improved)

    def _restore_life_on_streak_milestone(self) -> bool:
        reached_milestone = self.stats.unbroken_catches % LIFE_REWARD_STREAK == 0
        return reached_milestone and self._gain_life()

    def _gain_life(self) -> bool:
        if self.stats.lives == MAX_LIVES:
            return False
        self.stats.lives += 1
        self._add_ship_feedback(CoinEvent.LIFE_GAINED, "+1 life")
        return True

    def _check_bonus_coin(self) -> None:
        coin = self.drops.bonus_coin
        if self.player.actor.colliderect(coin.actor):
            self._catch_bonus_coin()
        elif coin.actor.bottom >= COIN_LANDING_Y:
            landing = (coin.actor.x, COIN_LANDING_Y)
            self.feedback.append(CoinFeedback(CoinEvent.BONUS_MISSED, landing))
            self.drops.is_bonus_falling = False

    def _catch_bonus_coin(self) -> None:
        multiplier_rose = self.stats.combo.extend()
        self.stats.unbroken_catches += 1
        base_points = (
            RAINBOW_COIN_POINTS if self.drops.is_rainbow_falling else BONUS_COIN_POINTS
        )
        points = base_points * self.stats.combo.multiplier * self.score_factor
        self.scores.award(points)
        label = _points_label(points, self.stats.combo.multiplier)
        event = (
            CoinEvent.RAINBOW_CAUGHT
            if self.drops.is_rainbow_falling
            else CoinEvent.BONUS_CAUGHT
        )
        self.feedback.append(
            CoinFeedback(
                event,
                self.drops.bonus_coin.actor.pos,
                label,
                rainbow=self.is_frenzy or self.drops.is_rainbow_falling,
            )
        )
        if multiplier_rose:
            self._add_ship_feedback(CoinEvent.COMBO_UP)
        if self.drops.is_rainbow_falling:
            self._start_frenzy(self.drops.bonus_coin.actor.pos)
        play_sound(self._bonus_sound_name(multiplier_rose))
        self.drops.clear_bonus()
        self._restore_life_on_streak_milestone()

    def _charge_frenzy(self, amount: int) -> bool:
        """Fill the gauge at top combo and start frenzy when it is full."""
        if self.is_frenzy or self.stats.combo.multiplier < MAX_MULTIPLIER:
            return False
        self.stats.frenzy_charge += amount
        if self.stats.frenzy_charge < FRENZY_CHARGE_GOAL:
            return False
        ship_position = (self.player.actor.x, self.player.actor.top)
        self._start_frenzy(ship_position, "Combo Frenzy!")
        return True

    def _start_frenzy(
        self, position: tuple[float, float], label: str | None = None
    ) -> None:
        if not self.is_frenzy:
            self.timers.frenzy_started_at_seconds = self.timers.elapsed_seconds
        self.timers.frenzy_seconds_left = FRENZY_SECONDS
        self.stats.frenzy_charge = 0
        self.feedback.append(
            CoinFeedback(CoinEvent.FRENZY_STARTED, position, label, rainbow=True)
        )

    def _bonus_sound_name(self, multiplier_rose: bool) -> str:
        if self.drops.is_rainbow_falling:
            return "rainbow"
        return "combo" if multiplier_rose else "bonus_coin"

    def _break_combo(self, *, one_tier_only: bool) -> None:
        had_multiplier = self.stats.combo.multiplier > 1
        self.stats.unbroken_catches = 0
        self.stats.frenzy_charge = 0
        if one_tier_only:
            self.stats.combo.drop_one_tier()
        else:
            self.stats.combo.reset()
        if had_multiplier:
            label = "Combo lost" if self.stats.combo.multiplier == 1 else "Combo down"
            self._add_ship_feedback(CoinEvent.COMBO_BROKEN, label)
            play_sound("combo_break")

    def _add_ship_feedback(
        self, event: CoinEvent, label: str | None = None, *, rainbow: bool = False
    ) -> None:
        position = (self.player.actor.x, self.player.actor.top)
        self.feedback.append(CoinFeedback(event, position, label, rainbow=rainbow))

    def _resolve_decoy(self, decoy: FallingCoin) -> CoinEvent | None:
        """Apply a decoy that hit the ship or the floor and say which happened."""
        if not decoy.is_released:
            return None
        is_comet = decoy.horizontal_drift != 0
        if self.player.actor.colliderect(decoy.actor):
            if self.powers.absorb_hit():
                self.feedback.append(
                    CoinFeedback(CoinEvent.SHIELD_BLOCKED, decoy.actor.pos, "Blocked!")
                )
                play_sound("shield_block")
                return CoinEvent.SHIELD_BLOCKED
            self.scores.score -= FAKE_COIN_PENALTY
            self._break_combo(one_tier_only=False)
            self.feedback.append(
                CoinFeedback(CoinEvent.FAKE_CAUGHT, decoy.actor.pos, comet=is_comet)
            )
            play_sound("fakecoin")
            return CoinEvent.FAKE_CAUGHT
        if self._is_passing_close(decoy):
            decoy.passed_close = True
        if decoy.actor.bottom >= COIN_LANDING_Y:
            impact_position = (decoy.actor.x, COIN_LANDING_Y)
            self.feedback.append(
                CoinFeedback(CoinEvent.DECOY_LANDED, impact_position, comet=is_comet)
            )
            self._play_decoy_landing_sound()
            if decoy.passed_close:
                self._reward_near_miss(decoy)
            return CoinEvent.DECOY_LANDED
        return None

    def _is_passing_close(self, decoy: FallingCoin) -> bool:
        ship = self.player.actor
        is_beside_ship = decoy.actor.bottom > ship.top and decoy.actor.top < ship.bottom
        side_gap = max(decoy.actor.left - ship.right, ship.left - decoy.actor.right)
        return is_beside_ship and 0 < side_gap <= NEAR_MISS_GAP

    def _reward_near_miss(self, decoy: FallingCoin) -> None:
        """Pay a little for dodging a decoy by a hair."""
        points = NEAR_MISS_POINTS * self.stats.combo.multiplier * self.score_factor
        self.scores.award(points)
        self.stats.near_misses += 1
        ship = self.player.actor
        side = 1 if decoy.actor.x > ship.x else -1
        position = (ship.x + side * (ship.width / 2 + 10), ship.centery)
        self.feedback.append(
            CoinFeedback(
                CoinEvent.NEAR_MISS,
                position,
                f"Near miss +{points}",
                rainbow=self.is_frenzy,
            )
        )
        if self._charge_frenzy(1):
            play_sound("rainbow")
        elif (
            self.timers.elapsed_seconds - self.timers.last_near_miss_sound_seconds
            >= NEAR_MISS_SOUND_GAP_SECONDS
        ):
            play_sound("near_miss")
            self.timers.last_near_miss_sound_seconds = self.timers.elapsed_seconds

    def _play_decoy_landing_sound(self) -> None:
        if (
            self.timers.elapsed_seconds - self.timers.last_decoy_land_sound_seconds
            >= DECOY_LAND_SOUND_GAP_SECONDS
        ):
            play_sound("decoy_land")
            self.timers.last_decoy_land_sound_seconds = self.timers.elapsed_seconds

    def _queue_gold_drop(self) -> None:
        self.drops.queue_gold(self.rules, self.player.actor, self.all_decoys)
