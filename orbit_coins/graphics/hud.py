"""Score, combo, level and lives panels and the controls bar."""

from math import sin

from pygame import Color, Rect

from orbit_coins.config import PLAYFIELD_BOTTOM, WINDOW_HEIGHT, WINDOW_WIDTH
from orbit_coins.core.events import CoinEvent
from orbit_coins.core.game import (
    FAKE_COIN_PENALTY,
    GOLD_COIN_POINTS,
    CoinGame,
)
from orbit_coins.core.round_state import MAX_LIVES
from orbit_coins.graphics.art import art
from orbit_coins.graphics.canvas import Canvas
from orbit_coins.graphics.event_icons import EventIcon, draw_icon_label
from orbit_coins.graphics.feedback import feedback_strength
from orbit_coins.graphics.palette import (
    COMBO_TINTS,
    GOLD,
    LIGHT_TEXT,
    MINT,
    MUTED_TEXT,
    RED,
    RUSH_COLOR,
)
from orbit_coins.graphics.shapes import line, polygon
from orbit_coins.graphics.widgets import angled_panel, draw_meter, draw_shortcut
from orbit_coins.services.audio import is_muted
from orbit_coins.services.typography import DISPLAY_FONT, UI_FONT

CONTROLS_TOP = WINDOW_HEIGHT - 48
HUD_CARD_TOP = PLAYFIELD_BOTTOM + 11
HUD_CARD_HEIGHT = CONTROLS_TOP - HUD_CARD_TOP - 11
HUD_CENTER_Y = HUD_CARD_TOP + HUD_CARD_HEIGHT // 2
CONTROLS_CENTER_Y = (CONTROLS_TOP + WINDOW_HEIGHT) // 2
LEVEL_BAR_PADDING = 20
BAR_BACKGROUND = "#0a1125"
BAR_EDGE = "#385273"
CARD_FILL = "#142439"
CARD_BORDER = "#547496"
HEART_SPACING = 28
HEART_OUTLINE = (
    (0, 9),
    (-10, -1),
    (-10, -5),
    (-6, -8),
    (-2, -8),
    (0, -5),
    (2, -8),
    (6, -8),
    (10, -5),
    (10, -1),
)


def draw_hud(screen: Canvas, game: CoinGame) -> None:
    """Draw the four status panels."""
    _draw_bar(screen, PLAYFIELD_BOTTOM, CONTROLS_TOP)
    _draw_score_panel(screen, game, _hud_panel(18, 160))
    _draw_combo_panel(screen, game, _hud_panel(192, 124))
    _draw_level_panel(screen, game, _hud_panel(330, 190))
    _draw_lives_panel(screen, game, _hud_panel(534, 168))


def _draw_bar(screen: Canvas, top: int, bottom: int) -> None:
    screen.draw.filled_rect(Rect(0, top, WINDOW_WIDTH, bottom - top), BAR_BACKGROUND)
    line(screen.surface, BAR_EDGE, (0, top), (WINDOW_WIDTH, top))


def _hud_panel(left: int, width: int) -> Rect:
    return Rect(left, HUD_CARD_TOP, width, HUD_CARD_HEIGHT)


def _draw_score_panel(screen: Canvas, game: CoinGame, panel: Rect) -> None:
    angled_panel(screen, panel, CARD_FILL, CARD_BORDER, bevel=9)
    coin_center = (panel.left + 24, HUD_CENTER_Y)
    screen.blit_hires_centered(art("coins"), coin_center)
    screen.draw.text(
        "Score",
        midleft=(panel.left + 50, HUD_CENTER_Y - 13),
        fontname=UI_FONT,
        fontsize=17,
        color=MUTED_TEXT,
    )
    score_bonus = feedback_strength(game.feedback, CoinEvent.GOLD_CAUGHT)
    screen.draw.text(
        str(game.scores.score),
        midleft=(panel.left + 50, HUD_CENTER_Y + 11),
        fontname=DISPLAY_FONT,
        fontsize=round(35 + score_bonus * 4),
        color=GOLD,
    )


def _draw_combo_panel(screen: Canvas, game: CoinGame, panel: Rect) -> None:
    angled_panel(screen, panel, CARD_FILL, CARD_BORDER, bevel=9)
    tint = Color(*COMBO_TINTS[game.stats.combo.multiplier - 1])
    broken = feedback_strength(game.feedback, CoinEvent.COMBO_BROKEN)
    pulse = feedback_strength(game.feedback, CoinEvent.COMBO_UP)
    shake = round(5 * broken * sin(game.timers.elapsed_seconds * 70))
    screen.draw.text(
        "Combo",
        center=(panel.centerx, HUD_CENTER_Y - 13),
        fontname=UI_FONT,
        fontsize=17,
        color=MUTED_TEXT,
    )
    screen.draw.text(
        f"x{game.stats.combo.multiplier}",
        center=(panel.centerx + shake, HUD_CENTER_Y + 11),
        fontname=DISPLAY_FONT,
        fontsize=round(35 + 9 * pulse),
        color=Color(RED).lerp(tint, 1 - broken),
    )


def _draw_level_panel(screen: Canvas, game: CoinGame, panel: Rect) -> None:
    angled_panel(screen, panel, "#101e35", "#446389", bevel=9)
    is_rush = game.rules.is_rush
    draw_icon_label(
        screen,
        EventIcon.RUSH if is_rush else EventIcon.LEVEL,
        f"Level {game.level}",
        (panel.centerx, HUD_CENTER_Y - 10),
        21,
        fontname=DISPLAY_FONT,
        fontsize=27,
        color=RUSH_COLOR if is_rush else LIGHT_TEXT,
    )
    catch_flash = feedback_strength(game.feedback, CoinEvent.GOLD_CAUGHT)
    track = Rect(
        panel.left + LEVEL_BAR_PADDING,
        HUD_CENTER_Y + 12,
        panel.width - 2 * LEVEL_BAR_PADDING,
        7,
    )
    fill = Color(RUSH_COLOR if is_rush else MINT).lerp("#ffffff", 0.7 * catch_flash)
    draw_meter(screen.surface, track, game.level_progress, fill)


def _draw_lives_panel(screen: Canvas, game: CoinGame, panel: Rect) -> None:
    angled_panel(screen, panel, "#142239", "#506588", bevel=9)
    screen.draw.text(
        "Lives",
        center=(panel.centerx, HUD_CENTER_Y - 12),
        fontname=UI_FONT,
        fontsize=17,
        color=MUTED_TEXT,
    )
    gained = feedback_strength(game.feedback, CoinEvent.LIFE_GAINED)
    lost = feedback_strength(game.feedback, CoinEvent.GOLD_MISSED)
    for index in range(MAX_LIVES):
        heart_x = panel.centerx + (index - (MAX_LIVES - 1) // 2) * HEART_SPACING
        pop = _heart_pop(index, game.stats.lives, gained, lost)
        just_lost = index == game.stats.lives and lost > 0.5
        is_full = index < game.stats.lives or just_lost
        center = (heart_x, HUD_CENTER_Y + 12)
        _draw_heart(screen, center, is_full=is_full, scale=1 + 0.4 * pop)


def _heart_pop(index: int, lives: int, gained: float, lost: float) -> float:
    if index == lives - 1:
        return gained
    if index == lives:
        return lost
    return 0.0


def _draw_heart(
    screen: Canvas, center: tuple[int, int], *, is_full: bool, scale: float
) -> None:
    center_x, center_y = center
    vertices = tuple(
        (center_x + offset_x * scale, center_y + offset_y * scale)
        for offset_x, offset_y in HEART_OUTLINE
    )
    polygon(screen.surface, RED if is_full else "#1b2944", vertices)
    polygon(screen.surface, "#ffc1cf" if is_full else "#5c7295", vertices, width=1)


def draw_controls(screen: Canvas) -> None:
    """Draw the key hints and coin values."""
    _draw_bar(screen, CONTROLS_TOP, WINDOW_HEIGHT)
    draw_shortcut(screen, 22, CONTROLS_CENTER_Y, ("←", "→", "A", "D"), "Move")
    draw_shortcut(screen, 200, CONTROLS_CENTER_Y, ("Esc",), "Pause")
    draw_shortcut(
        screen, 308, CONTROLS_CENTER_Y, ("M",), "Unmute" if is_muted() else "Mute"
    )
    screen.blit_hires_centered(art("coins"), (451, CONTROLS_CENTER_Y))
    screen.blit_hires_centered(art("fake_coin"), (583, CONTROLS_CENTER_Y))
    screen.draw.text(
        f"Gold +{GOLD_COIN_POINTS}",
        midleft=(476, CONTROLS_CENTER_Y),
        fontname=UI_FONT,
        fontsize=19,
        color=GOLD,
    )
    screen.draw.text(
        f"Decoy \N{MINUS SIGN}{FAKE_COIN_PENALTY}",
        midleft=(608, CONTROLS_CENTER_Y),
        fontname=UI_FONT,
        fontsize=19,
        color=RED,
    )
