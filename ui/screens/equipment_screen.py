from __future__ import annotations

import pygame

from actions.equip_item import EquipItem
from components.equipment import EQUIPMENT_SLOTS
from ui.screens.base import WorldScreen, ScreenFlags
from ui.selection import cycle_index
from world.items import equippable_items_for_player


class EquipmentScreen(WorldScreen):
    def flags(self) -> ScreenFlags:
        return ScreenFlags(equipment_menu_mode=True)

    def handle_events(self, session, manager, events) -> None:
        player = session.world.player
        if player is None:
            return

        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key == pygame.K_ESCAPE:
                from ui.screens.explore_screen import ExploreScreen

                session.message = "Equipment closed."
                manager.switch(session, ExploreScreen())
                continue

            if event.key in (pygame.K_LEFT, pygame.K_KP4):
                session.equipment_focus_slots = True
                continue

            if event.key in (pygame.K_RIGHT, pygame.K_KP6):
                session.equipment_focus_slots = False
                continue

            if event.key in (pygame.K_TAB, pygame.K_z):
                session.equipment_focus_slots = not session.equipment_focus_slots
                continue

            candidates = equippable_items_for_player(session.world, player)
            if session.equipment_focus_slots:
                if event.key in (pygame.K_DOWN, pygame.K_KP2):
                    session.equipment_slot_index = cycle_index(session.equipment_slot_index, 1, len(EQUIPMENT_SLOTS))
                elif event.key in (pygame.K_UP, pygame.K_KP8):
                    session.equipment_slot_index = cycle_index(session.equipment_slot_index, -1, len(EQUIPMENT_SLOTS))
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and candidates:
                    session.equipment_focus_slots = False
                continue

            if candidates:
                if event.key in (pygame.K_DOWN, pygame.K_KP2, pygame.K_TAB, pygame.K_z):
                    session.equipment_item_index = cycle_index(session.equipment_item_index, 1, len(candidates))
                elif event.key in (pygame.K_UP, pygame.K_KP8):
                    session.equipment_item_index = cycle_index(session.equipment_item_index, -1, len(candidates))
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    slot = EQUIPMENT_SLOTS[session.equipment_slot_index % len(EQUIPMENT_SLOTS)]
                    item = candidates[session.equipment_item_index]
                    session.queue_action(EquipItem(player, item, slot))
                    candidates_after = equippable_items_for_player(session.world, player)
                    if candidates_after:
                        session.equipment_item_index %= len(candidates_after)
                continue

            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                session.message = "Nothing equippable is available."
