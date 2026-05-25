from __future__ import annotations

from dataclasses import dataclass

import pygame

from components.ammo import Ammo
from components.bleeding import Bleeding
from components.burning import Burning
from components.appearance import Appearance
from components.equipment import EQUIPMENT_SLOTS, Equipment
from components.equippable import Equippable
from components.explosive_barrel import ExplosiveBarrel
from components.inventory import Inventory
from components.item import Item
from components.spellbook import Spell, SpellBook
from components.health import Health
from components.hostile import Hostile
from components.name import Name
from components.stats import Stats
from entities.entity import Entity
from actions.ranged import trace_line
from ui.screens.base import ScreenRenderPayload
from world.items import ammo_is_usable, entity_label, equippable_items_for_player, fireable_options_for_player, ground_items_at
from world.world import World


TILE_SIZE = 24
MAP_WIDTH = 40
MAP_HEIGHT = 25
RIGHT_PANEL_WIDTH = 320
PANEL_HEIGHT = 4
MAP_PIXEL_WIDTH = MAP_WIDTH * TILE_SIZE
MAP_PIXEL_HEIGHT = MAP_HEIGHT * TILE_SIZE
SCREEN_WIDTH = MAP_PIXEL_WIDTH + RIGHT_PANEL_WIDTH
SCREEN_HEIGHT = MAP_PIXEL_HEIGHT + PANEL_HEIGHT * TILE_SIZE
DEFAULT_ZOOM = 2
MIN_ZOOM = 1
MAX_ZOOM = 4

WALL_COLOR = (26, 28, 36)
FLOOR_COLOR = (53, 58, 71)
PANEL_COLOR = (15, 16, 20)
TEXT_COLOR = (230, 232, 239)
MUTED_TEXT = (160, 167, 180)
PLAYER_COLOR = (245, 245, 245)


@dataclass
class ActiveAnimation:
    x: int
    y: int
    glyph: str
    color: tuple[int, int, int]
    started_at: int
    duration_ms: int


@dataclass
class ActiveProjectile:
    path: list[tuple[int, int]]
    glyph: str
    color: tuple[int, int, int]
    started_at: int
    duration_ms: int


def _display_name(entity: Entity) -> str:
    name = entity.get(Name)
    return name.value if name else "something"


def _display_glyph(entity: Entity) -> tuple[str, tuple[int, int, int]]:
    appearance = entity.get(Appearance)
    if appearance is not None:
        return appearance.glyph, appearance.color
    return "?", MUTED_TEXT


def _entity_kind(entity: Entity) -> str:
    if entity.has(ExplosiveBarrel):
        return "barrel"
    if entity.has(Hostile):
        return "enemy"
    if entity.has(Item):
        return "item"
    return "thing"


def _entity_location_label(entity: Entity, origin_x: int, origin_y: int) -> str:
    if entity.x == origin_x and entity.y == origin_y:
        return "here"

    distance = abs(entity.x - origin_x) + abs(entity.y - origin_y)
    return f"{distance} away"


def _entity_status_label(entity: Entity) -> str:
    parts: list[str] = []
    bleeding = entity.get(Bleeding)
    if bleeding is not None:
        parts.append(f"bleed {bleeding.stacks}x/{bleeding.turns_remaining}t")
    burning = entity.get(Burning)
    if burning is not None:
        parts.append(f"burn {burning.damage_per_turn}/{burning.turns_remaining}t")
    return f" [{' ; '.join(parts)}]" if parts else ""


def _look_entities(world: World, origin_x: int, origin_y: int, radius: int = 6) -> list[Entity]:
    entities: list[Entity] = []
    for entity in world.entities:
        if world.player is entity:
            continue
        if abs(entity.x - origin_x) + abs(entity.y - origin_y) > radius:
            continue
        entities.append(entity)

    entities.sort(key=lambda entity: (abs(entity.x - origin_x) + abs(entity.y - origin_y), _display_name(entity)))
    return entities


def _render_list_line(font: pygame.font.Font, text: str, active: bool) -> pygame.Surface:
    color = TEXT_COLOR if active else MUTED_TEXT
    return font.render(text, True, color)


def _draw_side_panel(screen: pygame.Surface, small_font: pygame.font.Font, world: World, payload: ScreenRenderPayload) -> None:
    panel_left = MAP_PIXEL_WIDTH
    panel_top = 0
    panel_rect = pygame.Rect(panel_left, panel_top, RIGHT_PANEL_WIDTH, MAP_PIXEL_HEIGHT)
    pygame.draw.rect(screen, (12, 14, 19), panel_rect)
    pygame.draw.line(screen, (60, 64, 77), (panel_left, 0), (panel_left, MAP_PIXEL_HEIGHT), 2)

    player = world.player
    origin_x = payload.look_x if payload.look_mode else (player.x if player else 0)
    origin_y = payload.look_y if payload.look_mode else (player.y if player else 0)

    header = small_font.render("Look" if payload.look_mode else "Nearby", True, TEXT_COLOR)
    screen.blit(header, (panel_left + 12, 12))

    focus_label = small_font.render(f"At {origin_x},{origin_y}", True, MUTED_TEXT)
    screen.blit(focus_label, (panel_left + 12, 34))

    lines: list[tuple[str, str | None, tuple[int, int, int] | None, bool]] = []
    here_items = [entity for entity in world.entities_at(origin_x, origin_y) if entity.has(Item)]
    here_enemies = [entity for entity in world.entities_at(origin_x, origin_y) if entity.has(Hostile)]

    lines.append(("Here:", None, None, True))
    if here_items or here_enemies:
        for entity in here_items + here_enemies:
            if entity is player:
                continue
            label = f"{_entity_kind(entity)} {_display_name(entity)}"
            if entity.has(Item):
                label = entity_label(entity)
            lines.append((f"- {label}{_entity_status_label(entity)}", None, None, False))
    else:
        lines.append(("- nothing", None, None, False))

    lines.append(("Nearby:", None, None, True))
    nearby = _look_entities(world, origin_x, origin_y)
    if nearby:
        for entity in nearby[:10]:
            if entity is player:
                continue
            label = entity_label(entity) if entity.has(Item) else _display_name(entity)
            kind = _entity_kind(entity)
            location = _entity_location_label(entity, origin_x, origin_y)
            if entity.has(Item):
                glyph, color = _display_glyph(entity)
                lines.append((f"{kind} {label} ({location}){_entity_status_label(entity)}", glyph, color, False))
            else:
                lines.append((f"- {kind} {label} ({location}){_entity_status_label(entity)}", None, None, False))
    else:
        lines.append(("- nothing nearby", None, None, False))

    y = 64
    for text, glyph, color, active in lines:
        if glyph is not None and color is not None:
            glyph_surface = small_font.render(glyph, True, color)
            screen.blit(glyph_surface, (panel_left + 12, y))
            surface = _render_list_line(small_font, text, active)
            screen.blit(surface, (panel_left + 32, y))
        else:
            surface = _render_list_line(small_font, text, active)
            screen.blit(surface, (panel_left + 12, y))
        y += 22

    hint = small_font.render("L or Esc closes look", True, MUTED_TEXT)
    screen.blit(hint, (panel_left + 12, MAP_PIXEL_HEIGHT - 28))


def _choose_font() -> str | None:
    for font_name in ("dejavusansmono", "liberationmono", "couriernew", "monospace"):
        match = pygame.font.match_font(font_name)
        if match:
            return match
    return None


def create_font_pair() -> tuple[pygame.font.Font, pygame.font.Font]:
    font_name = _choose_font()
    font = pygame.font.Font(font_name, 20) if font_name else pygame.font.SysFont("monospace", 20)
    small_font = pygame.font.Font(font_name, 18) if font_name else pygame.font.SysFont("monospace", 18)
    return font, small_font


def zoomed_screen_size(zoom: int) -> tuple[int, int]:
    return SCREEN_WIDTH * zoom, SCREEN_HEIGHT * zoom


def draw_entity(screen: pygame.Surface, font: pygame.font.Font, entity: Entity) -> None:
    appearance = entity.get(Appearance)
    if appearance is None:
        return

    surface = font.render(appearance.glyph, True, appearance.color)
    rect = surface.get_rect()
    rect.center = (entity.x * TILE_SIZE + TILE_SIZE // 2, entity.y * TILE_SIZE + TILE_SIZE // 2)
    screen.blit(surface, rect)


def draw_animation(screen: pygame.Surface, font: pygame.font.Font, animation: ActiveAnimation, now_ms: int) -> None:
    elapsed = now_ms - animation.started_at
    if elapsed >= animation.duration_ms:
        return

    alpha = 255 - int(255 * (elapsed / animation.duration_ms))
    surface = font.render(animation.glyph, True, animation.color)
    surface.set_alpha(alpha)
    rect = surface.get_rect()
    rect.center = (animation.x * TILE_SIZE + TILE_SIZE // 2, animation.y * TILE_SIZE + TILE_SIZE // 2)
    screen.blit(surface, rect)


def cleanup_animations(animations: list[ActiveAnimation], now_ms: int) -> None:
    animations[:] = [animation for animation in animations if now_ms - animation.started_at < animation.duration_ms]


def cleanup_projectiles(projectiles: list[ActiveProjectile], now_ms: int) -> None:
    projectiles[:] = [projectile for projectile in projectiles if now_ms - projectile.started_at < projectile.duration_ms]


def draw_projectile(screen: pygame.Surface, font: pygame.font.Font, projectile: ActiveProjectile, now_ms: int) -> None:
    elapsed = now_ms - projectile.started_at
    if elapsed >= projectile.duration_ms:
        return

    if not projectile.path:
        return

    if len(projectile.path) == 1:
        x, y = projectile.path[0]
    else:
        step_duration = projectile.duration_ms / (len(projectile.path) - 1)
        index = min(len(projectile.path) - 1, int(elapsed / step_duration))
        x, y = projectile.path[index]

    surface = font.render(projectile.glyph, True, projectile.color)
    rect = surface.get_rect()
    rect.center = (x * TILE_SIZE + TILE_SIZE // 2, y * TILE_SIZE + TILE_SIZE // 2)
    screen.blit(surface, rect)


def draw_target_highlight(screen: pygame.Surface, font: pygame.font.Font, entity: Entity) -> None:
    surface = font.render("[]", True, (255, 230, 120))
    rect = surface.get_rect()
    rect.center = (entity.x * TILE_SIZE + TILE_SIZE // 2, entity.y * TILE_SIZE + TILE_SIZE // 2)
    screen.blit(surface, rect)


def draw_target_path(screen: pygame.Surface, world: World, target_x: int, target_y: int) -> None:
    player = world.player
    if player is None:
        return

    path = trace_line((player.x, player.y), (target_x, target_y))
    if len(path) < 2:
        return

    for x, y in path[1:]:
        rect = pygame.Rect(x * TILE_SIZE + 7, y * TILE_SIZE + 7, TILE_SIZE - 14, TILE_SIZE - 14)
        pygame.draw.rect(screen, (255, 220, 120, 90), rect, border_radius=3)
        pygame.draw.rect(screen, (255, 220, 120), rect, width=1, border_radius=3)


def draw_pickup_menu(screen: pygame.Surface, small_font: pygame.font.Font, items: list[Entity], selected_index: int, panel_top: int) -> None:
    overlay = pygame.Surface((MAP_PIXEL_WIDTH - 24, 170), pygame.SRCALPHA)
    overlay.fill((10, 12, 18, 220))
    title = small_font.render("Pick Up", True, TEXT_COLOR)
    overlay.blit(title, (12, 10))

    if not items:
        overlay.blit(small_font.render("No items here.", True, MUTED_TEXT), (12, 44))
    else:
        for index, item in enumerate(items):
            prefix = "> " if index == selected_index % len(items) else "  "
            line = f"{prefix}{entity_label(item)}"
            overlay.blit(_render_list_line(small_font, line, prefix == "> "), (12, 40 + index * 22))

    hint = small_font.render("Use up/down to cycle, Enter to take, Esc to cancel", True, MUTED_TEXT)
    overlay.blit(hint, (12, 126))
    screen.blit(overlay, (12, panel_top - 180))


def draw_equipment_menu(
    screen: pygame.Surface,
    small_font: pygame.font.Font,
    player: Entity,
    world: World,
    selected_slot_index: int,
    selected_item_index: int,
    focus_slots: bool,
    panel_top: int,
) -> None:
    overlay = pygame.Surface((MAP_PIXEL_WIDTH - 24, 240), pygame.SRCALPHA)
    overlay.fill((10, 12, 18, 220))
    title = small_font.render("Equipment", True, TEXT_COLOR)
    overlay.blit(title, (12, 10))

    equipment = player.get(Equipment)
    candidates = equippable_items_for_player(world, player)

    overlay.blit(small_font.render("Slot", True, MUTED_TEXT), (12, 38))
    overlay.blit(small_font.render("Item", True, MUTED_TEXT), (162, 38))
    overlay.blit(small_font.render("Items", True, MUTED_TEXT), (330, 38))

    for index, slot in enumerate(EQUIPMENT_SLOTS):
        item = equipment.slots.get(slot) if equipment else None
        item_name = entity_label(item) if item else "-"
        item_color = TEXT_COLOR if item else MUTED_TEXT
        slot_prefix = "> " if focus_slots and index == selected_slot_index % len(EQUIPMENT_SLOTS) else "  "
        slot_text = small_font.render(f"{slot_prefix}{slot}", True, TEXT_COLOR if slot_prefix == "> " else MUTED_TEXT)
        overlay.blit(slot_text, (12, 64 + index * 24))
        overlay.blit(small_font.render(item_name, True, item_color), (162, 64 + index * 24))

    if not candidates:
        overlay.blit(small_font.render("-", True, MUTED_TEXT), (330, 64))
    else:
        for index, item in enumerate(candidates):
            prefix = "> " if (not focus_slots and index == selected_item_index % len(candidates)) else "  "
            source = "inv" if item in _inventory_items(player) else "ground"
            line = f"{prefix}{entity_label(item)}  [{source}]"
            overlay.blit(small_font.render(line, True, TEXT_COLOR if prefix == "> " else MUTED_TEXT), (330, 64 + index * 22))

    hint = small_font.render("Left/Right switch columns, Enter equips, Esc closes", True, MUTED_TEXT)
    overlay.blit(hint, (12, 200))
    screen.blit(overlay, (12, panel_top - 250))


def _inventory_items(player: Entity) -> list[Entity]:
    inventory = player.get(Inventory)
    return list(inventory.items) if inventory else []


def draw_spell_menu(screen: pygame.Surface, small_font: pygame.font.Font, player: Entity, world: World, panel_top: int) -> None:
    overlay = pygame.Surface((MAP_PIXEL_WIDTH - 24, 260), pygame.SRCALPHA)
    overlay.fill((10, 12, 18, 220))
    title = small_font.render("Ranged", True, TEXT_COLOR)
    overlay.blit(title, (12, 10))

    equipment = player.get(Equipment)
    options = fireable_options_for_player(world, player)
    selected_index = equipment.ranged_selection_index if equipment is not None else 0
    current_index = 0

    sections = (
        ("Spells", "spell"),
        ("Ammo", "ammo"),
        ("Thrown", "thrown"),
    )
    y = 40
    for header, kind in sections:
        overlay.blit(small_font.render(header, True, TEXT_COLOR), (12, y))
        y += 24
        section_options = [option for option in options if option.kind == kind]
        if not section_options:
            overlay.blit(small_font.render("-", True, MUTED_TEXT), (24, y))
            y += 22
            continue

        for option in section_options:
            prefix = "> " if current_index == selected_index else "  "
            color = TEXT_COLOR if option.usable else MUTED_TEXT
            line = f"{prefix}{option.name}"
            overlay.blit(small_font.render(line, True, color), (24, y))
            y += 22
            current_index += 1
        y += 4

    hint = small_font.render("Z cycles any fireable, Enter closes, Esc cancels", True, MUTED_TEXT)
    overlay.blit(hint, (12, 214))
    screen.blit(overlay, (12, panel_top - 230))


def render_world(
    screen: pygame.Surface,
    font: pygame.font.Font,
    small_font: pygame.font.Font,
    world: World,
    animations: list[ActiveAnimation],
    projectiles: list[ActiveProjectile],
    payload: ScreenRenderPayload,
) -> None:
    screen.fill(PANEL_COLOR)

    right_panel = pygame.Rect(MAP_PIXEL_WIDTH, 0, RIGHT_PANEL_WIDTH, MAP_PIXEL_HEIGHT)
    pygame.draw.rect(screen, (12, 14, 19), right_panel)
    pygame.draw.line(screen, (60, 64, 77), (MAP_PIXEL_WIDTH, 0), (MAP_PIXEL_WIDTH, MAP_PIXEL_HEIGHT), 2)

    for y in range(world.height):
        for x in range(world.width):
            color = FLOOR_COLOR if world.tiles[y][x] else WALL_COLOR
            pygame.draw.rect(screen, color, pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE))

    for entity in world.entities:
        draw_entity(screen, font, entity)

    if payload.targeting_mode:
        if payload.target_entity is not None and not payload.target_free_mode:
            draw_target_path(screen, world, payload.target_x, payload.target_y)
            draw_target_highlight(screen, font, payload.target_entity)
        else:
            draw_target_path(screen, world, payload.target_x, payload.target_y)
            free_target_surface = font.render("[]", True, (255, 230, 120))
            free_target_rect = free_target_surface.get_rect()
            free_target_rect.center = (payload.target_x * TILE_SIZE + TILE_SIZE // 2, payload.target_y * TILE_SIZE + TILE_SIZE // 2)
            screen.blit(free_target_surface, free_target_rect)

    if payload.look_mode:
        look_surface = font.render("[]", True, (120, 220, 255))
        look_rect = look_surface.get_rect()
        look_rect.center = (payload.look_x * TILE_SIZE + TILE_SIZE // 2, payload.look_y * TILE_SIZE + TILE_SIZE // 2)
        screen.blit(look_surface, look_rect)

    now_ms = pygame.time.get_ticks()
    for animation in animations:
        draw_animation(screen, font, animation, now_ms)
    for projectile in projectiles:
        draw_projectile(screen, font, projectile, now_ms)

    panel_top = world.height * TILE_SIZE
    pygame.draw.rect(screen, PANEL_COLOR, pygame.Rect(0, panel_top, SCREEN_WIDTH, PANEL_HEIGHT * TILE_SIZE))
    pygame.draw.line(screen, (60, 64, 77), (0, panel_top), (SCREEN_WIDTH, panel_top), 2)

    player = world.player
    if player and player in world.entities:
        health = player.get(Health)
        stats = player.get(Stats)
        spellbook = player.get(SpellBook)
        name = _display_name(player)
        hud = f"{name}  HP {health.hp if health else 0}/{health.max_hp if health else 0}  STR {stats.strength if stats else 0}"
        selected = spellbook.current() if spellbook else None
        if selected is not None:
            hud += f"  SpellBook {selected.name} [{selected.kind}]  (f cast, z cycle)"
    else:
        hud = "The hero is gone."

    if payload.targeting_mode:
        hud += "  Targeting: lock-on or free tile, tab toggles, enter confirm, esc cancel"

    if payload.spell_menu_mode:
        hud += "  Ranged select open"

    if payload.crafting_menu_mode:
        hud += "  Crafting open"

    if payload.inventory_menu_mode:
        hud += "  Inventory open"

    if player is not None:
        equipment = player.get(Equipment)
        if equipment is not None:
            hud += f"  Mode {equipment.ranged_mode}"

    hostiles = sum(1 for entity in world.entities if entity.has(Hostile))
    footer = f"{hud}   Enemies: {hostiles}   Move: Numpad 1-9, 5/. wait   Look: l   Craft: c   Inv: i   Quit: Esc"
    hud_surface = small_font.render(footer, True, TEXT_COLOR)
    screen.blit(hud_surface, (12, panel_top + 10))

    log_lines: list[str] = []
    if payload.message:
        log_lines.append(payload.message)
    elif payload.state:
        log_lines.append(payload.state)

    for entry in payload.message_log[-3:]:
        if not log_lines or entry != log_lines[0]:
            log_lines.append(entry)

    y_offset = panel_top + 34
    for line in log_lines[:4]:
        message_surface = small_font.render(line, True, MUTED_TEXT)
        screen.blit(message_surface, (12, y_offset))
        y_offset += 18

    _draw_side_panel(screen, small_font, world, payload)

    if payload.pickup_menu_mode:
        draw_pickup_menu(screen, small_font, payload.pickup_items, payload.pickup_index, panel_top)

    if payload.equipment_menu_mode and player is not None:
        draw_equipment_menu(
            screen,
            small_font,
            player,
            world,
            payload.equipment_slot_index,
            payload.equipment_item_index,
            payload.equipment_focus_slots,
            panel_top,
        )

    if payload.spell_menu_mode and player is not None:
        draw_spell_menu(screen, small_font, player, world, panel_top)
