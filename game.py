from __future__ import annotations

import random

import pygame

from actions.move import Move
from actions.apply_status_effects import ApplyStatusEffects
from ai.hostile import choose_action as choose_hostile_action
from components.appearance import Appearance
from components.ammo import Ammo
from components.health import Health
from components.equipment import EQUIPMENT_SLOTS, Equipment
from components.equippable import Equippable
from components.hostile import Hostile
from components.inventory import Inventory
from components.item import Item
from components.name import Name
from components.player import Player
from components.channeling import Channeling
from components.blocking import Blocking
from components.spellbook import SpellBook
from components.stats import Stats
from entities.entity import Entity
from engine.action_queue import ActionQueue
from actions.ranged import flame_wheel, magic_bolt, sunder_mind
from ui.input import collect_player_intent
from ui.screens import ExploreScreen, GameSession, ScreenManager
import ui.rendering as ui_rendering
from world.generation import generate_dungeon
from world.world import World


def _display_name(entity: Entity) -> str:
    name = entity.get(Name)
    return name.value if name else "something"


def _build_player(x: int, y: int) -> Entity:
    player = Entity(x, y)
    player.add(Player())
    player.add(Blocking())
    player.add(Name("Harrison"))
    player.add(Appearance("@", ui_rendering.PLAYER_COLOR))
    player.add(Health(30, 30))
    player.add(Stats(5, 2))
    player.add(Inventory())
    player.add(Equipment())
    player.add(SpellBook([magic_bolt(), flame_wheel(), sunder_mind()]))
    return player


def _build_equippable_item(
    name: str,
    glyph: str,
    color: tuple[int, int, int],
    slot: str,
    melee_damage_bonus: int = 0,
    armor_bonus: int = 0,
    ammo_kind: str | tuple[str, ...] | list[str] | None = None,
) -> Entity:
    item = Entity(0, 0)
    item.add(Name(name))
    item.add(Appearance(glyph, color))
    item.add(Item())
    item.add(Equippable(slot, melee_damage_bonus=melee_damage_bonus, armor_bonus=armor_bonus, ammo_kind=ammo_kind))
    return item


def _build_ammo_item(name: str, glyph: str, color: tuple[int, int, int], kind: str, quantity: int, damage: int, range_: int, radius: int = 0) -> Entity:
    item = Entity(0, 0)
    item.add(Name(name))
    item.add(Appearance(glyph, color))
    item.add(Item())
    item.add(Ammo(kind, quantity, damage=damage, range=range_, glyph=glyph, color=color, radius=radius, cast_style="ammo"))
    return item


def _build_thrown_weapon(name: str, glyph: str, color: tuple[int, int, int], kind: str, quantity: int, damage: int, range_: int, radius: int = 0) -> Entity:
    item = Entity(0, 0)
    item.add(Name(name))
    item.add(Appearance(glyph, color))
    item.add(Item())
    item.add(Ammo(kind, quantity, damage=damage, range=range_, glyph=glyph, color=color, radius=radius, cast_style="thrown"))
    item.add(Equippable("mainhand", melee_damage_bonus=1, allowed_slots=("mainhand", "offhand")))
    return item


def _spawn_items(world: World, rng: random.Random, player_start: tuple[int, int]) -> None:
    start_x, start_y = player_start
    starter_items = [
        _build_equippable_item("Leather Cap", "^", (190, 170, 120), "head", armor_bonus=1),
        _build_equippable_item("Leather Boots", "]", (160, 120, 90), "feet", armor_bonus=1),
        _build_equippable_item("Short Sword", "/", (220, 220, 220), "mainhand", melee_damage_bonus=2),
        _build_equippable_item("Short Bow", "}", (205, 165, 110), "mainhand", melee_damage_bonus=1, ammo_kind="arrow"),
        _build_ammo_item("Arrows", "/", (210, 210, 120), "arrow", 6, damage=4, range_=8),
        _build_thrown_weapon("Kunai", "!", (180, 180, 200), "kunai", 6, damage=3, range_=6),
        _build_thrown_weapon("Grenade", "*", (220, 160, 90), "grenade", 6, damage=5, range_=5, radius=1),
    ]

    for item in starter_items:
        item.x = start_x
        item.y = start_y
        world.add(item)

    extra_items = [
        _build_equippable_item("Leather Armor", "[", (150, 120, 110), "torso", armor_bonus=2),
        _build_equippable_item("Wooden Shield", "(", (170, 150, 120), "offhand", armor_bonus=1),
        _build_ammo_item("Arrows", "/", (210, 210, 120), "arrow", 6, damage=4, range_=8),
        _build_thrown_weapon("Kunai", "!", (180, 180, 200), "kunai", 6, damage=3, range_=6),
        _build_thrown_weapon("Grenade", "*", (220, 160, 90), "grenade", 6, damage=5, range_=5, radius=1),
    ]

    for item in extra_items:
        position = _random_open_tile(world, rng, forbidden={(start_x, start_y)})
        item.x, item.y = position
        world.add(item)


def _random_open_tile(world: World, rng: random.Random, forbidden: set[tuple[int, int]]) -> tuple[int, int]:
    candidates = [
        (x, y)
        for y in range(world.height)
        for x in range(world.width)
        if world.tile_walkable(x, y)
        and (x, y) not in forbidden
        and not any(not entity.has(Item) for entity in world.entities_at(x, y))
    ]
    if not candidates:
        return next(iter(forbidden)) if forbidden else (0, 0)
    return rng.choice(candidates)


def _build_enemy(x: int, y: int, rng: random.Random, index: int) -> Entity:
    templates: list[tuple[str, str, tuple[int, int, int], int, int, int]] = [
        ("Goblin", "g", (80, 200, 120), 10, 3, 1),
        ("Bat", "b", (190, 190, 255), 6, 2, 3),
        ("Orc", "o", (220, 150, 90), 14, 4, 0),
    ]
    name, glyph, color, hp, strength, evasion = templates[index % len(templates)]
    enemy = Entity(x, y)
    enemy.add(Name(name))
    enemy.add(Appearance(glyph, color))
    enemy.add(Health(hp, hp))
    enemy.add(Stats(strength, evasion))
    enemy.add(Hostile(chase_range=18 + rng.randint(0, 6)))
    return enemy


def _hostile_turn(world: World) -> None:
    if world.action_queue is None:
        return

    for entity in list(world.entities):
        action = choose_hostile_action(entity, world)
        if action is not None:
            world.action_queue.push(action)


def _process_action(world: World, now_ms: int, animations: list[ui_rendering.ActiveAnimation], projectiles: list[ui_rendering.ActiveProjectile]) -> tuple[int, str]:
    assert world.action_queue is not None
    action = world.action_queue.pop()
    result = action.perform(world)

    for follow_up in result.follow_up_actions:
        world.action_queue.push(follow_up)

    for animation in result.animations:
        animations.append(
            ui_rendering.ActiveAnimation(animation.x, animation.y, animation.glyph, animation.color, now_ms, animation.duration_ms)
        )

    for projectile in result.projectiles:
        projectiles.append(
            ui_rendering.ActiveProjectile(projectile.path, projectile.glyph, projectile.color, now_ms, projectile.duration_ms)
        )

    if not isinstance(action, ApplyStatusEffects):
        world.action_queue.push(ApplyStatusEffects())

    return result.delay_ms, result.message


def _targetable_enemies(world: World) -> list[Entity]:
    player = world.player
    if player is None or player not in world.entities:
        return []

    enemies = []
    for entity in world.entities:
        if entity is player:
            continue
        if not entity.has(Hostile):
            continue
        enemies.append(entity)

    enemies.sort(key=lambda entity: (abs(entity.x - player.x) + abs(entity.y - player.y), _display_name(entity)))
    return enemies


def run() -> None:
    pygame.init()
    pygame.font.init()
    zoom_level = ui_rendering.DEFAULT_ZOOM
    screen = pygame.display.set_mode(ui_rendering.zoomed_screen_size(zoom_level))
    pygame.display.set_caption("Roguelike")
    clock = pygame.time.Clock()

    font, small_font = ui_rendering.create_font_pair()
    frame = pygame.Surface((ui_rendering.SCREEN_WIDTH, ui_rendering.SCREEN_HEIGHT))

    def set_zoom(new_zoom: int) -> None:
        nonlocal screen, zoom_level
        zoom_level = max(ui_rendering.MIN_ZOOM, min(ui_rendering.MAX_ZOOM, new_zoom))
        screen = pygame.display.set_mode(ui_rendering.zoomed_screen_size(zoom_level))

    rng = random.Random()
    world = World(ui_rendering.MAP_WIDTH, ui_rendering.MAP_HEIGHT)
    world.action_queue = ActionQueue()

    player_start, enemy_spawns = generate_dungeon(world, rng)
    player = _build_player(*player_start)
    world.player = player
    world.add(player)

    for index, spawn in enumerate(enemy_spawns):
        world.add(_build_enemy(spawn[0], spawn[1], rng, index))

    _spawn_items(world, rng, player_start)

    animations: list[ui_rendering.ActiveAnimation] = []
    projectiles: list[ui_rendering.ActiveProjectile] = []
    session = GameSession(world=world, target_provider=lambda: _targetable_enemies(world), message="Explore the dungeon and clear the hostiles.")
    manager = ScreenManager(ExploreScreen())
    manager.current.on_enter(session, manager)

    running = True

    while running:
        now_ms = pygame.time.get_ticks()
        flags = manager.flags()

        intent = collect_player_intent(
            world.player in world.entities and world.action_queue.empty(),
            targeting_mode=flags.targeting_mode,
            spell_menu_mode=flags.spell_menu_mode,
            pickup_menu_mode=flags.pickup_menu_mode,
            equipment_menu_mode=flags.equipment_menu_mode,
        )
        if intent and intent.quit:
            running = False
        elif intent and intent.zoom_in:
            set_zoom(zoom_level + 1)
        elif intent and intent.zoom_out:
            set_zoom(zoom_level - 1)
        else:
            manager.handle_intent(session, intent)

        ui_rendering.cleanup_animations(animations, now_ms)
        ui_rendering.cleanup_projectiles(projectiles, now_ms)

        while not world.action_queue.empty():
            delay_ms, new_message = _process_action(world, now_ms, animations, projectiles)
            if new_message:
                session.message = new_message

            player_alive = world.player is not None and world.player in world.entities
            hostiles_alive = any(entity.has(Hostile) for entity in world.entities)

            if world.action_queue.empty() and player_alive and session.needs_enemy_turn and hostiles_alive:
                _hostile_turn(world)
                session.needs_enemy_turn = False

            if not player_alive:
                session.state = "You died in the dungeon."
                session.needs_enemy_turn = False
                world.action_queue.q.clear()
            elif not hostiles_alive:
                session.state = "The dungeon is clear."
                session.needs_enemy_turn = False

        payload = manager.render_payload(session)
        ui_rendering.render_world(
            frame,
            font,
            small_font,
            world,
            animations,
            projectiles,
            payload,
        )
        pygame.transform.scale(frame, screen.get_size(), screen)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()