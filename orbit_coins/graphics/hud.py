"""Score, combo, level and lives panels and the controls bar."""

from functools import cache
from math import sin

from pygame import Color, Rect, Surface
from pygame.transform import smoothscale

from orbit_coins.config import PLAYFIELD_BOTTOM, WINDOW_HEIGHT, WINDOW_WIDTH
from orbit_coins.core.events import CoinEvent
from orbit_coins.core.combo import MAX_MULTIPLIER
from orbit_coins.core.game import (
    FAKE_COIN_PENALTY,
    FRENZY_SECONDS,
    GOLD_COIN_POINTS,
    CoinGame,
)
from orbit_coins.core.round_state import MAX_LIVES
from orbit_coins.graphics.art import art
from orbit_coins.graphics.canvas import Canvas
from orbit_coins.graphics.event_icons import EventIcon, draw_icon_label
from orbit_coins.graphics.feedback import feedback_strength
from orbit_coins.graphics.frenzy_effects import draw_rainbow_meter
from orbit_coins.graphics.palette import (
    COMBO_TINTS,
    GOLD,
    LIGHT_TEXT,
    MINT,
    MUTED_TEXT,
    RED,
    RUSH_COLOR,
)
from orbit_coins.graphics.shapes import line, polygon, rect
from orbit_coins.graphics.widgets import angled_panel, draw_meter, draw_shortcut
from orbit_coins.services.audio import is_muted
from orbit_coins.services.display import RENDER_SCALE
from orbit_coins.services.typography import DISPLAY_FONT, UI_FONT

CONTROLS_TOP = WINDOW_HEIGHT - 40
HUD_GAP = 10
HUD_CARD_TOP = PLAYFIELD_BOTTOM + HUD_GAP
HUD_CARD_HEIGHT = CONTROLS_TOP - HUD_CARD_TOP - HUD_GAP
HUD_MARGIN = 16
HUD_GUTTER = 12
HUD_CARD_WIDTHS = (164, 136, 184, 168)
LEGEND_ICON_SIZE = 24
HUD_CENTER_Y = HUD_CARD_TOP + HUD_CARD_HEIGHT // 2
CONTROLS_CENTER_Y = (CONTROLS_TOP + WINDOW_HEIGHT) // 2
LEVEL_BAR_PADDING = 20
BAR_BACKGROUND = "#0a1125"
BAR_EDGE = "#385273"
CARD_FILL = "#142439"
CARD_BORDER = "#547496"
HEART_SPACING = 28
COMBO_GAUGE_INSET = 16
COMBO_GAUGE_BOTTOM_GAP = 11
COMBO_GAUGE_HEIGHT = 3
COMBO_GAUGE_TRACK = "#0b1628"
GAUGE_GLOW_FROM = 0.7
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
    score, combo, level, lives = _hud_panels()
    _draw_score_panel(screen, game, score)
    _draw_combo_panel(screen, game, combo)
    _draw_level_panel(screen, game, level)
    _draw_lives_panel(screen, game, lives)


def _draw_bar(screen: Canvas, top: int, bottom: int) -> None:
    screen.draw.filled_rect(Rect(0, top, WINDOW_WIDTH, bottom - top), BAR_BACKGROUND)
    line(screen.surface, BAR_EDGE, (0, top), (WINDOW_WIDTH, top))


def _hud_panels() -> list[Rect]:
    """The four cards laid out left to right with even gutters."""
    panels = []
    left = HUD_MARGIN
    for width in HUD_CARD_WIDTHS:
        panels.append(Rect(left, HUD_CARD_TOP, width, HUD_CARD_HEIGHT))
        left += width + HUD_GUTTER
    return panels


def _draw_score_panel(screen: Canvas, game: CoinGame, panel: Rect) -> None:
    angled_panel(screen, panel, CARD_FILL, CARD_BORDER, bevel=9)
    coin_center = (panel.left + 24, HUD_CENTER_Y)
    screen.blit_hires_centered(art("coins"), coin_center)
    screen.draw.text(
        "Score",
        midleft=(panel.left + 50, HUD_CENTER_Y - 15),
        fontname=UI_FONT,
        fontsize=17,
        color=MUTED_TEXT,
    )
    score_bonus = feedback_strength(game.feedback, CoinEvent.GOLD_CAUGHT)
    screen.draw.text(
        str(game.scores.score),
        midleft=(panel.left + 50, HUD_CENTER_Y + 10),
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
        center=(panel.centerx, HUD_CENTER_Y - 19),
        fontname=UI_FONT,
        fontsize=17,
        color=MUTED_TEXT,
    )
    frenzy_flash = feedback_strength(game.feedback, CoinEvent.FRENZY_STARTED)
    number_color = Color(RED).lerp(tint, 1 - broken).lerp("#ffffff", frenzy_flash)
    screen.draw.text(
        f"x{game.stats.combo.multiplier}",
        center=(panel.centerx + shake, HUD_CENTER_Y + 4),
        fontname=DISPLAY_FONT,
        fontsize=round(33 + 9 * max(pulse, frenzy_flash)),
        color=number_color,
    )
    _draw_combo_gauge(screen, game, panel, tint)


def _draw_combo_gauge(screen: Canvas, game: CoinGame, panel: Rect, tint: Color) -> None:
    """Progress to the next multiplier, then the charge toward Combo Frenzy."""
    track = Rect(
        panel.left + COMBO_GAUGE_INSET,
        panel.bottom - COMBO_GAUGE_BOTTOM_GAP,
        panel.width - 2 * COMBO_GAUGE_INSET,
        COMBO_GAUGE_HEIGHT,
    )
    visual_time = game.timers.elapsed_seconds
    if game.is_frenzy:
        share = game.timers.frenzy_seconds_left / FRENZY_SECONDS
    elif game.stats.combo.multiplier == MAX_MULTIPLIER:
        share = game.frenzy_charge_share
    else:
        draw_meter(
            screen.surface,
            track,
            game.stats.combo.tier_progress,
            Color(tint).lerp(CARD_FILL, 0.35),
            track_color=COMBO_GAUGE_TRACK,
        )
        return
    draw_meter(screen.surface, track, 0, tint, track_color=COMBO_GAUGE_TRACK)
    draw_rainbow_meter(screen, track, share, visual_time)
    if share >= GAUGE_GLOW_FROM and not game.is_frenzy:
        shine = 0.5 + 0.5 * sin(visual_time * 9)
        glow_color = Color("#ffffff").lerp(CARD_FILL, 0.55 + 0.35 * shine)
        rect(screen.surface, glow_color, track.inflate(4, 4), width=1, border_radius=3)


def _draw_level_panel(screen: Canvas, game: CoinGame, panel: Rect) -> None:
    angled_panel(screen, panel, "#101e35", "#446389", bevel=9)
    is_rush = game.rules.is_rush
    draw_icon_label(
        screen,
        EventIcon.RUSH if is_rush else EventIcon.LEVEL,
        f"Level {game.level}",
        (panel.centerx, HUD_CENTER_Y - 11),
        21,
        fontname=DISPLAY_FONT,
        fontsize=27,
        color=RUSH_COLOR if is_rush else LIGHT_TEXT,
    )
    catch_flash = feedback_strength(game.feedback, CoinEvent.GOLD_CAUGHT)
    track = Rect(
        panel.left + LEVEL_BAR_PADDING,
        HUD_CENTER_Y + 15,
        panel.width - 2 * LEVEL_BAR_PADDING,
        7,
    )
    fill = Color(RUSH_COLOR if is_rush else MINT).lerp("#ffffff", 0.7 * catch_flash)
    draw_meter(screen.surface, track, game.level_progress, fill)


def _draw_lives_panel(screen: Canvas, game: CoinGame, panel: Rect) -> None:
    angled_panel(screen, panel, "#142239", "#506588", bevel=9)
    screen.draw.text(
        "Lives",
        center=(panel.centerx, HUD_CENTER_Y - 15),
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
        center = (heart_x, HUD_CENTER_Y + 13)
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
    draw_shortcut(screen, HUD_MARGIN, CONTROLS_CENTER_Y, ("←", "→", "A", "D"), "Move")
    draw_shortcut(screen, 200, CONTROLS_CENTER_Y, ("Esc",), "Pause")
    draw_shortcut(
        screen, 308, CONTROLS_CENTER_Y, ("M",), "Unmute" if is_muted() else "Mute"
    )
    screen.blit_hires_centered(_legend_icon("coins"), (462, CONTROLS_CENTER_Y))
    screen.blit_hires_centered(_legend_icon("fake_coin"), (586, CONTROLS_CENTER_Y))
    screen.draw.text(
        f"Gold +{GOLD_COIN_POINTS}",
        midleft=(480, CONTROLS_CENTER_Y),
        fontname=UI_FONT,
        fontsize=19,
        color=GOLD,
    )
    screen.draw.text(
        f"Decoy \N{MINUS SIGN}{FAKE_COIN_PENALTY}",
        midleft=(604, CONTROLS_CENTER_Y),
        fontname=UI_FONT,
        fontsize=19,
        color=RED,
    )


@cache
def _legend_icon(name: str) -> Surface:
    """A coin shrunk to fit the slimmer controls bar."""
    pixels = LEGEND_ICON_SIZE * RENDER_SCALE
    return smoothscale(art(name), (pixels, pixels))
