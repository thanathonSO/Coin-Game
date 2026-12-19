"""Settings panel: music and sound volume, and fullscreen."""

from dataclasses import dataclass
from enum import Enum, auto
from math import exp

from pygame import Color, Rect

from orbit_coins.config import CENTER_X
from orbit_coins.graphics.canvas import Canvas
from orbit_coins.graphics.palette import LIGHT_TEXT, MINT
from orbit_coins.graphics.shapes import circle, line, rect
from orbit_coins.graphics.widgets import angled_panel
from orbit_coins.services import window
from orbit_coins.services.audio import play_sound, set_sound_volume
from orbit_coins.services.music import set_music_volume
from orbit_coins.services.settings import VOLUME_STEPS, Settings, settings_store
from orbit_coins.services.typography import DISPLAY_FONT, UI_FONT

PANEL = Rect(136, 80, 448, 384)
PANEL_COLOR = "#101d34"
TITLE_Y = 136
ROW_LEFT = 176
ROW_WIDTH = 368
ROW_HEIGHT = 52
ROW_TOPS = (180, 244, 308)
BACK_BOUNDS = Rect(ROW_LEFT, 380, ROW_WIDTH, 48)
SEGMENT_SIZE = (10, 16)
SEGMENT_GAP = 4
CONTROL_RIGHT_PADDING = 20
SWITCH_SIZE = (52, 26)
MUTED_INK = "#8fa3c4"
TRACK_INK = "#22324e"


class Row(Enum):
    """One line of the settings panel."""

    MUSIC = auto()
    SOUNDS = auto()
    FULLSCREEN = auto()
    BACK = auto()


ROW_LABELS = {Row.MUSIC: "Music", Row.SOUNDS: "Sounds", Row.FULLSCREEN: "Fullscreen"}


def apply_settings(settings: Settings) -> None:
    """Make the game match the saved preferences."""
    set_music_volume(settings.music_volume / VOLUME_STEPS)
    set_sound_volume(settings.sound_volume / VOLUME_STEPS)
    if settings.fullscreen != window.is_fullscreen():
        window.toggle_fullscreen()


def toggle_fullscreen_and_remember() -> None:
    """Flip fullscreen and save the choice for next time."""
    window.toggle_fullscreen()
    settings_store().change(fullscreen=window.is_fullscreen())


def _row_bounds(row: Row) -> Rect:
    if row is Row.BACK:
        return BACK_BOUNDS
    return Rect(ROW_LEFT, ROW_TOPS[list(Row).index(row)], ROW_WIDTH, ROW_HEIGHT)


def _segment_bounds(row_bounds: Rect, index: int) -> Rect:
    width, height = SEGMENT_SIZE
    slider_width = VOLUME_STEPS * width + (VOLUME_STEPS - 1) * SEGMENT_GAP
    left = row_bounds.right - CONTROL_RIGHT_PADDING - slider_width
    segment = Rect(left + index * (width + SEGMENT_GAP), 0, width, height)
    segment.centery = row_bounds.centery
    return segment


@dataclass
class SettingsMenu:
    """Focus, input and drawing for the settings panel."""

    focus_index: int = 0
    is_finished: bool = False

    def __post_init__(self) -> None:
        self.focus_amounts = [float(index == 0) for index in range(len(Row))]

    @property
    def focused_row(self) -> Row:
        """Row that keyboard input changes."""
        return list(Row)[self.focus_index]

    def update(self, delta_seconds: float) -> None:
        """Ease the focus highlight."""
        blend = 1 - exp(-18 * delta_seconds)
        for index, amount in enumerate(self.focus_amounts):
            target = float(index == self.focus_index)
            self.focus_amounts[index] += (target - amount) * blend

    def move_focus(self, direction: int) -> None:
        """Focus the next or previous row."""
        self._focus((self.focus_index + direction) % len(Row))

    def adjust(self, direction: int) -> None:
        """Turn the focused volume down or up, or flip fullscreen."""
        row = self.focused_row
        if row is Row.FULLSCREEN:
            self._toggle_fullscreen()
        elif row in (Row.MUSIC, Row.SOUNDS):
            self._set_volume(row, self._volume(row) + direction)

    def confirm(self) -> None:
        """Enter on the focused row."""
        if self.focused_row is Row.BACK:
            self.close()
        elif self.focused_row is Row.FULLSCREEN:
            self._toggle_fullscreen()

    def close(self) -> None:
        """Leave the panel."""
        self.is_finished = True
        play_sound("ui_back")

    def point_at(self, position: tuple[int, int]) -> None:
        """Focus the row under the pointer."""
        for index, row in enumerate(Row):
            if _row_bounds(row).collidepoint(position):
                self._focus(index)

    def click(self, position: tuple[int, int]) -> None:
        """Act on whatever the click landed on."""
        for row in Row:
            bounds = _row_bounds(row)
            if not bounds.collidepoint(position):
                continue
            if row is Row.BACK:
                self.close()
            elif row is Row.FULLSCREEN:
                self._toggle_fullscreen()
            else:
                self._click_slider(row, bounds, position)

    def _click_slider(self, row: Row, bounds: Rect, position: tuple[int, int]) -> None:
        for index in range(VOLUME_STEPS):
            if (
                _segment_bounds(bounds, index)
                .inflate(SEGMENT_GAP, 16)
                .collidepoint(position)
            ):
                chosen = index + 1
                self._set_volume(row, 0 if chosen == self._volume(row) == 1 else chosen)
                return

    def _focus(self, index: int) -> None:
        if index != self.focus_index:
            self.focus_index = index
            play_sound("ui_focus")

    def _volume(self, row: Row) -> int:
        settings = settings_store().current
        return settings.music_volume if row is Row.MUSIC else settings.sound_volume

    def _set_volume(self, row: Row, volume: int) -> None:
        volume = min(VOLUME_STEPS, max(0, volume))
        if volume == self._volume(row):
            return
        field = "music_volume" if row is Row.MUSIC else "sound_volume"
        apply_settings(settings_store().change(**{field: volume}))
        play_sound("ui_focus")

    def _toggle_fullscreen(self) -> None:
        toggle_fullscreen_and_remember()
        play_sound("ui_confirm")

    def draw(self, screen: Canvas) -> None:
        """Draw the panel over whatever is behind it."""
        angled_panel(screen, PANEL, PANEL_COLOR, "#6c8cb2", bevel=23)
        line(
            screen.surface,
            MINT,
            (PANEL.left + 30, PANEL.top + 1),
            (PANEL.left + 126, PANEL.top + 1),
            2,
        )
        screen.draw.text(
            "Settings",
            center=(CENTER_X, TITLE_Y),
            fontname=DISPLAY_FONT,
            fontsize=58,
            color=LIGHT_TEXT,
        )
        settings = settings_store().current
        for index, row in enumerate(Row):
            focus = self.focus_amounts[index]
            bounds = _row_bounds(row)
            if row is Row.BACK:
                _draw_back(screen, bounds, focus)
                continue
            _draw_row_frame(screen, bounds, ROW_LABELS[row], focus)
            if row is Row.FULLSCREEN:
                _draw_switch(screen, bounds, is_on=settings.fullscreen)
            else:
                volume = (
                    settings.music_volume if row is Row.MUSIC else settings.sound_volume
                )
                _draw_slider(screen, bounds, volume, focus)


def _draw_row_frame(screen: Canvas, bounds: Rect, label: str, focus: float) -> None:
    fill = Color("#14213b").lerp(Color("#22385a"), focus)
    border = Color("#33496b").lerp(Color("#a9c7ec"), focus)
    angled_panel(screen, bounds, fill, border, bevel=10)
    screen.draw.text(
        label,
        midleft=(bounds.left + 20 + round(3 * focus), bounds.centery),
        fontname=UI_FONT,
        fontsize=24,
        color=LIGHT_TEXT,
    )


def _draw_slider(screen: Canvas, bounds: Rect, volume: int, focus: float) -> None:
    for index in range(VOLUME_STEPS):
        segment = _segment_bounds(bounds, index)
        is_filled = index < volume
        color = Color(MINT) if is_filled else Color(TRACK_INK)
        if is_filled:
            color = color.lerp("#4f8f86", 0.5 * (1 - (index + 1) / VOLUME_STEPS))
        rect(screen.surface, color, segment, border_radius=3)
    first = _segment_bounds(bounds, 0)
    screen.draw.text(
        str(volume),
        midright=(first.left - 12, bounds.centery),
        fontname=DISPLAY_FONT,
        fontsize=24,
        color=Color(MUTED_INK).lerp(LIGHT_TEXT, focus),
    )


def _draw_switch(screen: Canvas, bounds: Rect, *, is_on: bool) -> None:
    switch = Rect((0, 0), SWITCH_SIZE)
    switch.midright = (bounds.right - CONTROL_RIGHT_PADDING, bounds.centery)
    radius = switch.height // 2
    rect(screen.surface, MINT if is_on else TRACK_INK, switch, border_radius=radius)
    knob_x = switch.right - radius if is_on else switch.left + radius
    circle(screen.surface, "#f4fbff", (knob_x, switch.centery), radius - 4)
    screen.draw.text(
        "On" if is_on else "Off",
        midright=(switch.left - 12, bounds.centery),
        fontname=UI_FONT,
        fontsize=20,
        color=MINT if is_on else MUTED_INK,
    )


def _draw_back(screen: Canvas, bounds: Rect, focus: float) -> None:
    fill = Color("#65bfab").lerp(Color("#adffdb"), focus)
    border = Color("#9debd2").lerp(Color("#e4fff4"), focus)
    angled_panel(screen, bounds.move(0, 5), "#060d1c", "#1d3650")
    angled_panel(screen, bounds, fill, border)
    screen.draw.text(
        "Back",
        center=bounds.center,
        fontname=UI_FONT,
        fontsize=24,
        color="#0a2930",
    )
