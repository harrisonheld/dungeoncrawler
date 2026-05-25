from __future__ import annotations

import random

import pygame

from actions.apply_status_effects import ApplyStatusEffects
from actions.move import Move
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
from components.channeling import Channeling
from components.spellbook import SpellBook
from components.stats import Stats
from entities.entity import Entity
from engine.action_queue import ActionQueue
from ui.screens import GameSession, MainMenuScreen, ScreenManager
import ui.rendering as ui_rendering
from world.world import World


def _display_name(entity: Entity) -> str:
    name = entity.get(Name)
    return name.value if name else "something"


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


def _push_message(session: GameSession, message: str) -> None:
    if not message:
        return

    session.message = message
    session.message_log.append(message)
    if len(session.message_log) > 6:
        session.message_log[:] = session.message_log[-6:]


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
    animations: list[ui_rendering.ActiveAnimation] = []
    projectiles: list[ui_rendering.ActiveProjectile] = []
    session = GameSession(world=None, rng=rng, target_provider=lambda: [], message="")
    manager = ScreenManager(MainMenuScreen())
    manager.current.on_enter(session, manager)

    running = True

    while running:
        now_ms = pygame.time.get_ticks()
        flags = manager.flags()

        events = pygame.event.get()
        filtered_events: list[pygame.event.Event] = []
        for event in events:
            if event.type == pygame.QUIT:
                running = False
                continue
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_EQUALS, pygame.K_KP_PLUS):
                set_zoom(zoom_level + 1)
                continue
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                set_zoom(zoom_level - 1)
                continue
            filtered_events.append(event)

        if session.world is not None:
            manager.refresh(session)

        allow_input = session.world is None or (
            session.world.player is not None
            and session.world.player in session.world.entities
            and session.world.action_queue is not None
            and session.world.action_queue.empty()
        )

        if allow_input:
            manager.handle_events(session, filtered_events)

        if session.should_quit:
            running = False
            continue

        if session.world is not None and session.world.action_queue is not None:
            ui_rendering.cleanup_animations(animations, now_ms)
            ui_rendering.cleanup_projectiles(projectiles, now_ms)

            while not session.world.action_queue.empty():
                delay_ms, new_message = _process_action(session.world, now_ms, animations, projectiles)
                if new_message:
                    _push_message(session, new_message)

                player_alive = session.world.player is not None and session.world.player in session.world.entities
                hostiles_alive = any(entity.has(Hostile) for entity in session.world.entities)

                if session.world.action_queue.empty() and player_alive and session.needs_enemy_turn and hostiles_alive:
                    _hostile_turn(session.world)
                    session.needs_enemy_turn = False

                if not player_alive:
                    session.state = "You died in the dungeon."
                    session.needs_enemy_turn = False
                    session.world.action_queue.q.clear()
                elif not hostiles_alive:
                    session.state = "The dungeon is clear."
                    session.needs_enemy_turn = False

            manager.refresh(session)

        manager.render(session, frame, font, small_font, animations, projectiles)
        pygame.transform.scale(frame, screen.get_size(), screen)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()