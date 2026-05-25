from __future__ import annotations

import pygame

from actions.cast_ranged import CastRanged
from actions.ranged import path_is_clear
from components.ammo import Ammo
from components.equipment import Equipment
from components.explosive_barrel import ExplosiveBarrel
from components.health import Health
from components.name import Name
from components.spellbook import SpellBook
from entities.entity import Entity
from ui.screens.base import WorldScreen, ScreenFlags
from world.items import all_ammo_items_for_player, ammo_is_usable


class TargetingScreen(WorldScreen):
    def flags(self) -> ScreenFlags:
        return ScreenFlags(targeting_mode=True)

    def on_enter(self, session, manager) -> None:
        player = session.world.player if session.world else None
        if player is None:
            return

        targets = session.targets()
        session.target_free_mode = False
        if targets:
            session.target_index %= len(targets)
            session.target_x = targets[session.target_index].x
            session.target_y = targets[session.target_index].y
        else:
            session.target_x = player.x
            session.target_y = player.y

    def handle_events(self, session, manager, events) -> None:
        targets = session.targets()
        if targets:
            session.target_index %= len(targets)
        else:
            session.target_index = 0

        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key == pygame.K_ESCAPE:
                from ui.screens.explore_screen import ExploreScreen

                session.message = "Targeting cancelled."
                manager.switch(session, ExploreScreen())
            elif event.key in (pygame.K_TAB, pygame.K_f):
                session.target_free_mode = not session.target_free_mode
                if session.target_free_mode:
                    player = session.world.player
                    if player is not None:
                        if targets:
                            chosen = targets[session.target_index]
                            session.target_x = chosen.x
                            session.target_y = chosen.y
                        else:
                            session.target_x = player.x
                            session.target_y = player.y
                    session.message = "Free tile targeting enabled."
                else:
                    session.message = "Lock-on targeting enabled."
            elif event.key in (pygame.K_DOWN, pygame.K_KP2):
                if session.target_free_mode:
                    session.target_y = min(session.world.height - 1, session.target_y + 1)
                elif targets:
                    session.target_index = (session.target_index + 1) % len(targets)
            elif event.key in (pygame.K_UP, pygame.K_KP8):
                if session.target_free_mode:
                    session.target_y = max(0, session.target_y - 1)
                elif targets:
                    session.target_index = (session.target_index - 1) % len(targets)
            elif event.key in (pygame.K_LEFT, pygame.K_KP4) and session.target_free_mode:
                session.target_x = max(0, session.target_x - 1)
            elif event.key in (pygame.K_RIGHT, pygame.K_KP6) and session.target_free_mode:
                session.target_x = min(session.world.width - 1, session.target_x + 1)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and targets:
                player = session.world.player
                if player is None:
                    return

                if session.target_free_mode:
                    target = _free_target_entity(session.world, session.target_x, session.target_y)
                    if target is None and not session.world.tile_walkable(session.target_x, session.target_y):
                        session.message = "The path is blocked."
                        return

                    probe = target if target is not None else Entity(session.target_x, session.target_y)
                    if not path_is_clear(session.world, player, probe):
                        session.message = "The path is blocked."
                        return

                    session.queue_action(CastRanged(player, target, session.target_x, session.target_y), uses_turn=True)
                else:
                    target = targets[session.target_index]
                    range_limit = _current_ranged_range(session.world, player)
                    if range_limit is not None:
                        distance = max(abs(target.x - player.x), abs(target.y - player.y))
                        if distance > range_limit:
                            target_name = target.get(Name).value if target.get(Name) else "target"
                            session.message = f"{target_name} is out of range."
                            return

                    if not path_is_clear(session.world, player, target):
                        session.message = "The path is blocked."
                        return

                    session.queue_action(CastRanged(player, target, target.x, target.y), uses_turn=True)

                from ui.screens.explore_screen import ExploreScreen

                manager.switch(session, ExploreScreen())
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and session.target_free_mode:
                player = session.world.player
                if player is None:
                    return

                target = _free_target_entity(session.world, session.target_x, session.target_y)
                if target is None and not session.world.tile_walkable(session.target_x, session.target_y):
                    session.message = "The path is blocked."
                    return

                probe = target if target is not None else Entity(session.target_x, session.target_y)
                if not path_is_clear(session.world, player, probe):
                    session.message = "The path is blocked."
                    return

                session.queue_action(CastRanged(player, target, session.target_x, session.target_y), uses_turn=True)

                from ui.screens.explore_screen import ExploreScreen

                manager.switch(session, ExploreScreen())


def _current_ranged_range(world, player) -> int | None:
    spellbook = player.get(SpellBook)
    equipment = player.get(Equipment)

    if equipment is not None and equipment.ranged_mode in ("ammo", "weapon"):
        ammo_items = all_ammo_items_for_player(world, player)
        if ammo_items:
            selected = ammo_items[equipment.selected_ammo_index % len(ammo_items)]
            if ammo_is_usable(player, selected):
                ammo = selected.get(Ammo)
                if ammo is not None:
                    return ammo.range

    if spellbook is not None:
        option = spellbook.current()
        if option is not None:
            return option.range

    return None


def _free_target_entity(world, x: int, y: int):
    for entity in world.entities:
        if entity.x != x or entity.y != y:
            continue
        if entity.get(Health) is not None or entity.has(ExplosiveBarrel):
            return entity
    return None
