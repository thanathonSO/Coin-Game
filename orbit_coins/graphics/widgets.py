"""Panels, meters, key hints and menu buttons."""

from dataclasses import dataclass
from enum import Enum, auto
from math import exp
from typing import NamedTuple

from pygame import Color, Rect, Surface

from orbit_coins.config import CENTER_X
from orbit_coins.graphics.canvas import Canvas
from orbit_coins.graphics.event_icons import EventIcon, draw_event_icon
from orbit_coins.graphics.palette import LIGHT_TEXT, METER_TRACK, TEXT_OUTLINE
from orbit_coins.graphics.shapes import line, polygon, rect
from orbit_coins.services.audio import play_sound
from orbit_coins.services.typography import DISPLAY_FONT, UI_FONT

KEYCAP_INK = "#e6efff"
BANNER_RISE_PIXELS = 7


class Action(Enum):
    """What a menu button does."""

    START = auto()
    EXIT = auto()
    RESUME = auto()
    RETRY = auto()
    MENU = auto()
    SETTINGS = auto()


@dataclass(frozen=True)
class Button:
    """One menu button."""

    action: Action
    label: str
    bounds: Rect
    primary: bool = False
    font_size: int = 24


class BannerLine(NamedTuple):
    """Text and style of one announcement line."""

    text: str
    top: int
    fontsize: int
    color: str
    outline_width: float


def angled_panel(
    screen: Canvas,
    bounds: Rect,
    fill: Color | str,
    border: Color | str,
    bevel: int = 13,
) -> None:
    """Draw a panel with two cut corners."""
    vertices = (
        (bounds.left + bevel, bounds.top),
        (bounds.right, bounds.top),
        (bounds.right, bounds.bottom - bevel),
        (bounds.right - bevel, bounds.bottom),
        (bounds.left, bounds.bottom),
        (bounds.left, bounds.top + bevel),
    )
    polygon(screen.surface, fill, vertices)
    polygon(screen.surface, border, vertices, width=1)


def draw_meter(
    surface: Surface,
    track: Rect,
    share: float,
    color: Color | str,
    track_color: str = METER_TRACK,
) -> None:
    """Draw a bar filled to the given share."""
    rect(surface, track_color, track, border_radius=3)
    filled_width = round(track.width * share)
    if filled_width > 0:
        filled = Rect(track.left, track.top, filled_width, track.height)
        rect(surface, color, filled, border_radius=3)


def draw_banner_line(
    screen: Canvas,
    banner: BannerLine,
    arrival: float,
    alpha: float,
    *,
    icon: EventIcon | None = None,
) -> None:
    """Draw one line of an announcement that rises into place as it arrives."""
    center_y = banner.top + round(BANNER_RISE_PIXELS * (1 - arrival))
    if icon is not None:
        draw_event_icon(screen, icon, (CENTER_X, center_y - 50), 44, alpha)
    screen.draw.text(
        banner.text,
        center=(CENTER_X, center_y),
        fontname=DISPLAY_FONT,
        fontsize=banner.fontsize,
        color=banner.color,
        owidth=banner.outline_width,
        ocolor=TEXT_OUTLINE,
        alpha=alpha,
    )


def draw_shortcut(
    screen: Canvas, left: int, center_y: int, keys: tuple[str, ...], label: str
) -> None:
    """Draw key caps followed by what they do."""
    for key in keys:
        key_width = max(24, 12 + 6 * len(key))
        _draw_keycap(screen, Rect(left, center_y - 12, key_width, 24), key)
        left += key_width + 5
    screen.draw.text(
        label,
        midleft=(left + 5, center_y - 1),
        fontname=UI_FONT,
        fontsize=18,
        color="#bdcee9",
    )


def _draw_keycap(screen: Canvas, keycap: Rect, key: str) -> None:
    rect(screen.surface, "#182841", keycap, border_radius=4)
    rect(screen.surface, "#435d80", keycap, width=1, border_radius=4)
    if key in ("←", "→"):
        _draw_arrow(screen, keycap.center, -1 if key == "←" else 1)
        return
    screen.draw.text(
        key, center=keycap.center, fontname=UI_FONT, fontsize=15, color=KEYCAP_INK
    )


def _draw_arrow(screen: Canvas, center: tuple[int, int], direction: int) -> None:
    center_x, center_y = center
    tip = (center_x + 4 * direction, center_y)
    line(screen.surface, KEYCAP_INK, (center_x - 4 * direction, center_y), tip)
    for offset_y in (-3, 3):
        barb = (tip[0] - 3 * direction, center_y + offset_y)
        line(screen.surface, KEYCAP_INK, tip, barb)


class ButtonGroup:
    """Buttons that share keyboard and mouse focus."""

    def __init__(self, buttons: tuple[Button, ...]) -> None:
        self.buttons = buttons
        self.focus_index = 0
        self.focus_amounts = [1.0] + [0.0] * (len(buttons) - 1)
        self.pressed_index: int | None = None
        self.pointer_index: int | None = None

    @property
    def focused_action(self) -> Action:
        """Action of the focused button."""
        return self.buttons[self.focus_index].action

    def focus_on(self, action: Action) -> None:
        """Focus the button with this action without a sound."""
        for index, button in enumerate(self.buttons):
            if button.action is action:
                self.focus_index = index
                self.focus_amounts = [
                    float(i == index) for i in range(len(self.buttons))
                ]

    def move_focus(self, direction: int) -> None:
        """Focus the next or previous button."""
        self._focus((self.focus_index + direction) % len(self.buttons))

    def point_at(self, position: tuple[int, int]) -> None:
        """Focus the button under the pointer."""
        self.pointer_index = self._button_at(position)
        if self.pointer_index is not None:
            self._focus(self.pointer_index)

    def press_at(self, position: tuple[int, int]) -> None:
        """Remember which button the click started on."""
        self.point_at(position)
        self.pressed_index = self.pointer_index

    def release_at(self, position: tuple[int, int]) -> Action | None:
        """Return the action if released on the pressed button."""
        pressed_index = self.pressed_index
        self.pressed_index = None
        if pressed_index is not None and pressed_index == self._button_at(position):
            return self.buttons[pressed_index].action
        return None

    def _focus(self, button_index: int) -> None:
        if self.focus_index != button_index:
            self.focus_index = button_index
            play_sound("ui_focus")

    def _button_at(self, position: tuple[int, int]) -> int | None:
        for index, button in enumerate(self.buttons):
            if button.bounds.collidepoint(position):
                return index
        return None

    def update(self, delta_seconds: float) -> None:
        """Animate the focus highlight."""
        blend = 1 - exp(-18 * delta_seconds)
        for index, amount in enumerate(self.focus_amounts):
            target = float(self.focus_index == index)
            self.focus_amounts[index] += (target - amount) * blend

    def draw(self, screen: Canvas, confirming_action: Action | None) -> None:
        """Draw every button."""
        for index, button in enumerate(self.buttons):
            pressed = index == self.pressed_index == self.pointer_index
            pressed = pressed or button.action is confirming_action
            _draw_button(screen, button, self.focus_amounts[index], pressed)


def _draw_button(screen: Canvas, button: Button, focus: float, pressed: bool) -> None:
    bounds = button.bounds.move(0, 3 if pressed else 0)
    if button.primary:
        fill = Color("#65bfab").lerp(Color("#adffdb"), focus)
        border = Color("#9debd2").lerp(Color("#e4fff4"), focus)
        ink = "#0a2930"
    else:
        fill = Color("#14213b").lerp(Color("#2b4365"), focus)
        border = Color("#425777").lerp(Color("#a9c7ec"), focus)
        ink = LIGHT_TEXT
    if pressed:
        fill = fill.lerp(Color("#081427"), 0.16)
    angled_panel(screen, bounds.move(0, 5), "#060d1c", "#1d3650")
    angled_panel(screen, bounds, fill, border)

    center_y = bounds.centery
    icon_x = bounds.left + 25
    line(screen.surface, ink, (icon_x, center_y - 5), (icon_x + 6, center_y), 2)
    line(screen.surface, ink, (icon_x + 6, center_y), (icon_x, center_y + 5), 2)
    label_x = bounds.left + 49 + round(3 * focus)
    screen.draw.text(
        button.label,
        midleft=(label_x, center_y),
        fontname=UI_FONT,
        fontsize=button.font_size,
        color=ink,
    )
    if focus > 0.04:
        marker_x = bounds.right - 19
        marker_width = max(1, round(8 * focus))
        line(
            screen.surface,
            ink,
            (marker_x, center_y),
            (marker_x + marker_width, center_y),
            2,
        )
