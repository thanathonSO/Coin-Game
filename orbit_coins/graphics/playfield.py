"""Compose one frame of play."""

from pygame import Color, Rect

from orbit_coins.config import (
    CENTER_X,
    COIN_LANDING_Y,
    DECK_TOP,
    PLAYFIELD_BOTTOM,
    WINDOW_WIDTH,
)
from orbit_coins.core.combo import ComboTracker
from orbit_coins.core.game import (
    FRENZY_POINT_FACTOR,
    FRENZY_SECONDS,
    LEVEL_BANNER_SECONDS,
    PHYSICS_STEP_SECONDS,
    READY_DURATION_SECONDS,
    SHIP_BREAKUP_DELAY_SECONDS,
    CoinGame,
)
from orbit_coins.core.powerups import PowerKind
from orbit_coins.graphics.art import art, comet_coin
from orbit_coins.graphics.canvas import Canvas
from orbit_coins.graphics.drops import DropStyle, draw_drop, glow
from orbit_coins.graphics.easing import smoothstep
from orbit_coins.graphics.event_icons import EventIcon, draw_event_icon
from orbit_coins.graphics.feedback import draw_feedback
from orbit_coins.graphics.frenzy_effects import draw_frenzy_edge, frenzy_edge_strength
from orbit_coins.graphics.hazard_overlay import (
    draw_hazard_backdrop,
    draw_hazard_meter,
    draw_hazard_warning,
    draw_timed_meter,
)
from orbit_coins.graphics.hud import draw_controls, draw_hud
from orbit_coins.graphics.palette import (
    COMBO_TINTS,
    GOLD,
    MINT,
    RUSH_COLOR,
    TEXT_OUTLINE,
)
from orbit_coins.graphics.power_effects import (
    draw_magnet_field,
    draw_pickup_ring,
    draw_shield_bubble,
)
from orbit_coins.graphics.shapes import line
from orbit_coins.graphics.ship import draw_ship
from orbit_coins.graphics.ship_breakup import draw_ship_breakup
from orbit_coins.graphics.sky import draw_sky
from orbit_coins.graphics.widgets import BannerLine, draw_banner_line, draw_meter
from orbit_coins.services.typography import DISPLAY_FONT

METER_TOP = 24
METER_STACK_SPACING = 40
FRENZY_METER_COLOR = "#eab4ff"
GLOW_BASE_RADIUS = 42
GLOW_RADIUS_PER_TIER = 7
GLOW_BASE_ALPHA = 80
GLOW_ALPHA_PER_TIER = 30
GOLD_TRAIL_TINT = (254, 184, 64)
DECOY_TRAIL_TINT = (235, 78, 122)
COMET_TRAIL_TINT = (237, 94, 103)
BONUS_TRAIL_TINT = (80, 190, 255)
PICKUP_TRAIL_TINTS = {
    PowerKind.MAGNET: (170, 120, 255),
    PowerKind.SHIELD: (90, 220, 250),
}


def draw_game(screen: Canvas, game: CoinGame, frame_blend: float) -> None:
    """Draw the sky, drops, ship, effects and HUD."""
    visual_time = max(
        0.0, game.timers.elapsed_seconds - PHYSICS_STEP_SECONDS * (1 - frame_blend)
    )
    player_x = (
        game.player.previous_x
        + (game.player.actor.x - game.player.previous_x) * frame_blend
    )
    drop_blend = frame_blend
    if game.is_game_over:
        player_x = game.player.actor.x
        drop_blend = 1.0
    sky_progress = 1 - game.timers.level_banner_seconds / LEVEL_BANNER_SECONDS
    draw_sky(screen, visual_time, game.level, sky_progress)
    frenzy_light = (
        0.0
        if game.is_game_over
        else frenzy_edge_strength(
            game.timers.frenzy_seconds_left,
            visual_time - game.timers.frenzy_started_at_seconds,
        )
    )
    draw_hazard_backdrop(screen, game, visual_time, edge_visibility=1 - frenzy_light)
    draw_frenzy_edge(screen, frenzy_light, visual_time)
    _draw_flight_deck(screen, round(player_x), game.stats.combo)
    _draw_round_prompt(screen, game)

    ship_center = (round(player_x), round(game.player.actor.y))
    is_ship_whole = (
        not game.is_game_over
        or game.timers.game_over_age_seconds < SHIP_BREAKUP_DELAY_SECONDS
    )
    if game.timers.ready_seconds == 0:
        _draw_drops(screen, game, visual_time, drop_blend)
    if is_ship_whole:
        draw_magnet_field(screen, game, ship_center, visual_time)
        draw_ship(screen, game, player_x, visual_time)
        draw_shield_bubble(screen, game, ship_center, visual_time)
    if game.is_game_over:
        draw_ship_breakup(
            screen,
            (round(player_x), round(game.player.actor.y)),
            game.timers.game_over_age_seconds,
        )
    draw_feedback(screen, game.feedback)
    _draw_event_meters(screen, game)
    draw_hud(screen, game)
    draw_controls(screen)


def _draw_drops(
    screen: Canvas, game: CoinGame, visual_time: float, frame_blend: float
) -> None:
    for index, decoy in enumerate(game.all_decoys):
        if decoy.horizontal_drift:
            style = DropStyle(comet_coin(), COMET_TRAIL_TINT, spin_phase=1.7 + index)
        else:
            style = DropStyle(
                art("fake_coin"), DECOY_TRAIL_TINT, spin_phase=1.7 + index
            )
        draw_drop(screen, decoy, style, visual_time, frame_blend)
    if game.is_game_over:
        return
    if game.powers.is_falling:
        _draw_pickup(screen, game, visual_time, frame_blend)
    if game.drops.is_bonus_falling:
        style = _bonus_style(game, visual_time)
        draw_drop(screen, game.drops.bonus_coin, style, visual_time, frame_blend)
    style = DropStyle(art("coins"), GOLD_TRAIL_TINT, spin_phase=0)
    draw_drop(screen, game.drops.gold_coin, style, visual_time, frame_blend)


def _draw_pickup(
    screen: Canvas, game: CoinGame, visual_time: float, frame_blend: float
) -> None:
    item = game.powers.item
    sprite_name = game.powers.kind.value
    if item.is_released:
        center_x = item.previous_x + (item.actor.x - item.previous_x) * frame_blend
        center_y = item.previous_y + (item.actor.y - item.previous_y) * frame_blend
        center = (round(center_x), round(center_y))
        draw_pickup_ring(screen, sprite_name, center, visual_time)
    tint = PICKUP_TRAIL_TINTS[game.powers.kind]
    style = DropStyle(art(sprite_name), tint, spin_phase=0, spins=False)
    draw_drop(screen, item, style, visual_time, frame_blend)


def _bonus_style(game: CoinGame, visual_time: float) -> DropStyle:
    if not game.drops.is_rainbow_falling:
        return DropStyle(art("bonus_coin"), BONUS_TRAIL_TINT, spin_phase=3.1)
    tint = tuple(_rainbow_color(visual_time * 1.4))[:3]
    return DropStyle(art("rainbow_coin"), tint, spin_phase=3.1)


def _draw_flight_deck(screen: Canvas, ship_x: int, combo: ComboTracker) -> None:
    tint = COMBO_TINTS[combo.multiplier - 1]
    tier = combo.multiplier - 1
    radius = GLOW_BASE_RADIUS + GLOW_RADIUS_PER_TIER * tier
    halo = glow(radius, tint, GLOW_BASE_ALPHA + GLOW_ALPHA_PER_TIER * tier)
    halo.set_alpha(round(255 * (0.65 + 0.35 * combo.tier_progress)))
    screen.draw.filled_rect(
        Rect(0, DECK_TOP, WINDOW_WIDTH, PLAYFIELD_BOTTOM - DECK_TOP), "#101b33"
    )
    screen.blit(halo, (ship_x - radius, DECK_TOP - 8 - radius))
    line(screen.surface, "#48688c", (0, DECK_TOP), (WINDOW_WIDTH, DECK_TOP))
    line(screen.surface, "#283e5d", (0, COIN_LANDING_Y), (WINDOW_WIDTH, COIN_LANDING_Y))
    for marker_x in range(6, WINDOW_WIDTH, 28):
        color = tint if abs(marker_x - ship_x) < 67 else "#375175"
        line(
            screen.surface,
            color,
            (marker_x, DECK_TOP + 9),
            (marker_x + 5, DECK_TOP + 3),
            2,
        )


def _draw_event_meters(screen: Canvas, game: CoinGame) -> None:
    if game.is_game_over:
        return
    next_top = METER_TOP
    if game.is_frenzy:
        share = game.timers.frenzy_seconds_left / FRENZY_SECONDS
        draw_timed_meter(
            screen,
            f"FRENZY x{FRENZY_POINT_FACTOR}",
            share,
            FRENZY_METER_COLOR,
            next_top,
            icon=EventIcon.FRENZY,
        )
        next_top += METER_STACK_SPACING
    draw_hazard_meter(screen, game, next_top)


def _rainbow_color(phase: float) -> Color:
    color = Color(0)
    color.hsva = ((phase * 360) % 360, 55, 100, 100)
    return color


def _draw_round_prompt(screen: Canvas, game: CoinGame) -> None:
    if game.timers.ready_seconds > 0:
        _draw_ready_prompt(screen, game.timers.ready_seconds)
    elif game.hazard.is_warning and not game.is_game_over:
        draw_hazard_warning(screen, game)
    elif game.timers.level_banner_seconds > 0 and not game.is_game_over:
        _draw_level_banner(screen, game)


def _draw_ready_prompt(screen: Canvas, ready_seconds: float) -> None:
    draw_event_icon(screen, EventIcon.READY, (CENTER_X, 132), 44)
    screen.draw.text(
        "Ready?",
        center=(CENTER_X, 188),
        fontname=DISPLAY_FONT,
        fontsize=54,
        color=MINT,
        owidth=1.0,
        ocolor=TEXT_OUTLINE,
    )
    track = Rect(CENTER_X - 74, 226, 148, 6)
    share = ready_seconds / READY_DURATION_SECONDS
    draw_meter(screen.surface, track, share, MINT, track_color="#304763")


def _draw_level_banner(screen: Canvas, game: CoinGame) -> None:
    progress = 1 - game.timers.level_banner_seconds / LEVEL_BANNER_SECONDS
    arrival = smoothstep(progress / 0.17)
    opacity = arrival * (1 - smoothstep((progress - 0.65) / 0.35))
    top = 120 + METER_STACK_SPACING * (game.is_frenzy and game.hazard.is_active)
    is_rush = game.rules.is_rush
    draw_banner_line(
        screen,
        BannerLine(f"Level {game.level}", top, 52, GOLD, 1.4),
        arrival,
        opacity,
        icon=EventIcon.RUSH if is_rush else EventIcon.LEVEL,
    )
    if is_rush:
        draw_banner_line(
            screen,
            BannerLine("Bonus Rush! Misses are free", top + 46, 24, RUSH_COLOR, 1.2),
            arrival,
            opacity,
        )
