"""Scene flow: home, play, pause and results."""

from dataclasses import dataclass
from enum import Enum, auto

from pgzero.keyboard import keys
from pygame import QUIT, Rect
from pygame.event import Event, post

from orbit_coins.core.game import (
    PHYSICS_STEP_SECONDS,
    SHIP_BREAKUP_DELAY_SECONDS,
    SHIP_BREAKUP_DURATION_SECONDS,
    CoinGame,
)
from orbit_coins.graphics.canvas import Canvas
from orbit_coins.graphics.event_icons import prepare_event_icons
from orbit_coins.graphics.feedback import perfect_punch_zoom
from orbit_coins.graphics.frenzy_effects import prepare_frenzy_effects
from orbit_coins.graphics.playfield import draw_game
from orbit_coins.graphics.ship_breakup import prepare_ship_breakup
from orbit_coins.graphics.sky import prepare_sky
from orbit_coins.graphics.widgets import Action, Button, ButtonGroup
from orbit_coins.screens.menu import draw_main_menu
from orbit_coins.screens.results import (
    NEW_BEST_REVEAL_SECONDS,
    draw_round_overlay,
    draw_shade,
    draw_transition,
    prepare_results,
    round_buttons,
)
from orbit_coins.screens.settings import SettingsMenu
from orbit_coins.services.audio import play_sound, toggle_mute
from orbit_coins.services.music import (
    MENU_MIX,
    SILENCE,
    MusicMix,
    blend_music,
    restart_game_music,
    update_music,
)

CONFIRM_SECONDS = 0.15
STEP_TOLERANCE_SECONDS = 1e-10
MAX_SIMULATION_FRAME_SECONDS = 0.125
PAUSED_MUSIC_LEVEL = 0.35
DRIVE_FULL_MULTIPLIER = 3
RESULTS_MUSIC_LEVEL = 0.7
SETTINGS_SHADE_ALPHA = 150
RESULTS_DELAY_SECONDS = (
    SHIP_BREAKUP_DELAY_SECONDS + SHIP_BREAKUP_DURATION_SECONDS + 0.18
)


class Scene(Enum):
    """Screen currently shown."""

    HOME = auto()
    PLAYING = auto()
    PAUSED = auto()
    RESULTS = auto()
    SETTINGS = auto()


NEW_ROUND_ACTIONS = (Action.START, Action.RETRY)


@dataclass
class PendingAction:
    """A chosen button, waiting for its press animation to finish."""

    action: Action
    seconds_left: float = CONFIRM_SECONDS


@dataclass
class Overlay:
    """State of the pause or results screen currently shown."""

    opened_seconds: float = 0.0
    new_best_announced: bool = False


class OrbitSession:
    """Own the game and switch between screens."""

    def __init__(self) -> None:
        self.game = CoinGame()
        self.elapsed_seconds = 0.0
        self.simulation_remainder_seconds = 0.0
        self.pending: PendingAction | None = None
        self.quit_requested = False
        self.overlay = Overlay()
        self.settings_menu = SettingsMenu()
        self.scene_under_settings = Scene.HOME
        prepare_sky()
        prepare_ship_breakup()
        prepare_results()
        prepare_event_icons()
        prepare_frenzy_effects()
        self._open_home()

    def _open_home(self) -> None:
        self.scene = Scene.HOME
        self.buttons = ButtonGroup(
            (
                Button(Action.START, "Play", Rect(44, 292, 250, 56), primary=True),
                Button(Action.SETTINGS, "Settings", Rect(44, 362, 250, 48)),
                Button(Action.EXIT, "Quit", Rect(44, 422, 250, 48)),
            )
        )

    def _open_overlay(self, scene: Scene) -> None:
        self.scene = scene
        self.overlay = Overlay(opened_seconds=self.elapsed_seconds)
        self.buttons = round_buttons(paused=scene is Scene.PAUSED)

    def update(
        self, delta_seconds: float, moving_left: bool, moving_right: bool
    ) -> None:
        """Advance the game or the menu by one frame."""
        self.elapsed_seconds += delta_seconds
        blend_music(self._music_mix())
        update_music(delta_seconds)
        if self.scene is Scene.PLAYING:
            self._advance_playfield(delta_seconds, moving_left, moving_right)
            return
        if self.scene is Scene.SETTINGS:
            self._advance_settings(delta_seconds)
            return

        self.buttons.update(delta_seconds)
        self._announce_new_best()
        self._advance_confirmation(delta_seconds)

    def _music_mix(self) -> MusicMix:
        """Which music layers fit what is on screen right now."""
        scene = self.scene
        if scene is Scene.SETTINGS:
            scene = self.scene_under_settings
        if scene is Scene.HOME:
            return MENU_MIX
        if scene is Scene.RESULTS:
            return MusicMix(menu=RESULTS_MUSIC_LEVEL)
        if scene is Scene.PAUSED:
            return MusicMix(base=PAUSED_MUSIC_LEVEL)
        if self.game.is_game_over:
            return SILENCE
        multiplier = self.game.stats.combo.multiplier
        drive = min(1.0, (multiplier - 1) / (DRIVE_FULL_MULTIPLIER - 1))
        if self.game.hazard.is_active or self.game.hazard.is_warning:
            drive = 1.0
        return MusicMix(base=1.0, drive=drive, frenzy=float(self.game.is_frenzy))

    def _advance_settings(self, delta_seconds: float) -> None:
        self.settings_menu.update(delta_seconds)
        if not self.settings_menu.is_finished:
            return
        if self.scene_under_settings is Scene.PAUSED:
            self.scene = Scene.PAUSED
            self.buttons = round_buttons(paused=True)
        else:
            self._open_home()
        self.buttons.focus_on(Action.SETTINGS)

    def _advance_confirmation(self, delta_seconds: float) -> None:
        """Run the chosen action once its short press animation has finished."""
        if self.pending is None:
            return
        self.pending.seconds_left -= delta_seconds
        if self.pending.seconds_left <= 0:
            action = self.pending.action
            self.pending = None
            self._run_action(action)

    def _announce_new_best(self) -> None:
        overlay_age = self.elapsed_seconds - self.overlay.opened_seconds
        is_due = overlay_age >= NEW_BEST_REVEAL_SECONDS
        should_announce = self.scene is Scene.RESULTS and self.game.scores.is_new_best
        if should_announce and is_due and not self.overlay.new_best_announced:
            self.overlay.new_best_announced = True
            play_sound("new_best")

    def _advance_playfield(
        self, delta_seconds: float, moving_left: bool, moving_right: bool
    ) -> None:
        self.simulation_remainder_seconds += min(
            delta_seconds, MAX_SIMULATION_FRAME_SECONDS
        )
        while (
            self.simulation_remainder_seconds
            >= PHYSICS_STEP_SECONDS - STEP_TOLERANCE_SECONDS
        ):
            self.simulation_remainder_seconds = max(
                0.0, self.simulation_remainder_seconds - PHYSICS_STEP_SECONDS
            )
            self.game.update(PHYSICS_STEP_SECONDS, moving_left, moving_right)
            if self.game.timers.game_over_age_seconds >= RESULTS_DELAY_SECONDS:
                play_sound("gameover")
                self._open_overlay(Scene.RESULTS)
                return

    def draw(self, screen: Canvas) -> None:
        """Draw the current scene."""
        behind = self.scene_under_settings if self.scene is Scene.SETTINGS else None
        if Scene.HOME in (self.scene, behind):
            draw_main_menu(screen, self.elapsed_seconds)
        else:
            frame_blend = min(
                1.0, self.simulation_remainder_seconds / PHYSICS_STEP_SECONDS
            )
            draw_game(screen, self.game, frame_blend)
            if self.scene not in (Scene.PLAYING, Scene.SETTINGS):
                draw_round_overlay(
                    screen,
                    self.game,
                    paused=self.scene is Scene.PAUSED,
                    age_seconds=self.elapsed_seconds - self.overlay.opened_seconds,
                )
        if self.scene is Scene.SETTINGS:
            draw_shade(screen, SETTINGS_SHADE_ALPHA)
            self.settings_menu.draw(screen)
            return
        pending_action = self.pending.action if self.pending else None
        if self.scene is not Scene.PLAYING:
            self.buttons.draw(screen, pending_action)
        if self.pending and pending_action in NEW_ROUND_ACTIONS:
            draw_transition(screen, 1 - self.pending.seconds_left / CONFIRM_SECONDS)

    def camera_zoom(self) -> float:
        """Zoom to apply to the whole frame."""
        if self.scene is not Scene.PLAYING:
            return 1.0
        return perfect_punch_zoom(self.game.feedback)

    def key_down(self, key: int) -> None:
        """Handle mute, pause and menu keys."""
        if key == keys.M:
            toggle_mute()
            play_sound("ui_focus")
        elif self.pending is not None:
            return
        elif self.scene is Scene.SETTINGS:
            self._settings_key(key)
        elif key == keys.ESCAPE:
            self._back()
        elif self.scene is not Scene.PLAYING:
            if key in (keys.UP, keys.DOWN, keys.TAB):
                self.buttons.move_focus(-1 if key == keys.UP else 1)
            elif key in (keys.RETURN, keys.KP_ENTER, keys.SPACE):
                self._confirm(self.buttons.focused_action)

    def _settings_key(self, key: int) -> None:
        menu = self.settings_menu
        if key == keys.ESCAPE:
            menu.close()
        elif key in (keys.UP, keys.DOWN, keys.TAB):
            menu.move_focus(-1 if key == keys.UP else 1)
        elif key in (keys.LEFT, keys.RIGHT, keys.A, keys.D):
            menu.adjust(-1 if key in (keys.LEFT, keys.A) else 1)
        elif key in (keys.RETURN, keys.KP_ENTER, keys.SPACE):
            menu.confirm()

    def point_at(self, position: tuple[int, int]) -> None:
        """Handle pointer movement in menus."""
        if self.scene is Scene.SETTINGS:
            self.settings_menu.point_at(position)
        elif self._accepts_menu_input():
            self.buttons.point_at(position)

    def press_at(self, position: tuple[int, int]) -> None:
        """Handle a mouse press in menus."""
        if self._accepts_menu_input() and self.scene is not Scene.SETTINGS:
            self.buttons.press_at(position)

    def release_at(self, position: tuple[int, int]) -> None:
        """Handle a mouse release in menus."""
        if self.scene is Scene.SETTINGS:
            self.settings_menu.click(position)
        elif self._accepts_menu_input():
            action = self.buttons.release_at(position)
            if action is not None:
                self._confirm(action)

    def _accepts_menu_input(self) -> bool:
        return self.scene is not Scene.PLAYING and self.pending is None

    def _confirm(self, action: Action) -> None:
        self.pending = PendingAction(action)
        play_sound("ui_confirm")

    def _back(self) -> None:
        if self.scene is Scene.PLAYING:
            if self.game.is_game_over:
                return
            play_sound("ui_back")
            self._open_overlay(Scene.PAUSED)
        elif self.scene is Scene.PAUSED:
            self._confirm(Action.RESUME)
        elif self.scene is Scene.RESULTS:
            self._confirm(Action.MENU)

    def _run_action(self, action: Action) -> None:
        if action in NEW_ROUND_ACTIONS:
            self.game.start_new_round()
            self.simulation_remainder_seconds = 0.0
            self.scene = Scene.PLAYING
            restart_game_music()
            play_sound("launch")
        elif action is Action.RESUME:
            self.scene = Scene.PLAYING
        elif action is Action.MENU:
            self._open_home()
        elif action is Action.SETTINGS:
            self.scene_under_settings = self.scene
            self.settings_menu = SettingsMenu()
            self.scene = Scene.SETTINGS
        elif action is Action.EXIT:
            self.quit_requested = True
            post(Event(QUIT))
