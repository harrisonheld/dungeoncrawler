from __future__ import annotations

import pygame

from actions.cast_ranged import CastRanged
from actions.move import Move
from actions.pickup_item import PickupItem
from components.equipment import Equipment
from components.spellbook import SpellBook
from ui.screens.base import WorldScreen
from world.items import equippable_items_for_player, ground_items_at


class ExploreScreen(WorldScreen):
    def handle_events(self, session, manager, events) -> None:
        player = session.world.player
        if player is None or player not in session.world.entities:
            return

        spellbook = player.get(SpellBook)
        selected_spell = spellbook.current() if spellbook else None

        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key in (pygame.K_KP5, pygame.K_PERIOD):
                session.queue_action(Move(player, 0, 0), uses_turn=True)
            elif event.key == pygame.K_z:
                from ui.screens.ranged_menu_screen import RangedMenuScreen

                manager.switch(session, RangedMenuScreen())
                session.message = "Ranged menu opened."
            elif event.key == pygame.K_g:
                items = ground_items_at(session.world, player.x, player.y)
                if len(items) == 1:
                    session.queue_action(PickupItem(player, items[0]))
                elif items:
                    from ui.screens.pickup_screen import PickupScreen

                    session.pickup_items = items
                    session.pickup_index = 0
                    session.message = "Select an item to pick up."
                    manager.switch(session, PickupScreen())
                else:
                    session.message = "There is nothing here to pick up."
            elif event.key == pygame.K_e:
                equipment_items = equippable_items_for_player(session.world, player)
                if equipment_items:
                    from ui.screens.equipment_screen import EquipmentScreen

                    session.equipment_focus_slots = True
                    session.equipment_slot_index = 0
                    session.equipment_item_index = 0
                    session.message = "Choose a slot and item to equip."
                    manager.switch(session, EquipmentScreen())
                else:
                    session.message = "Nothing equippable is available."
            elif event.key == pygame.K_l:
                from ui.screens.look_screen import LookScreen

                manager.switch(session, LookScreen())
                session.message = "Look around."
            elif event.key == pygame.K_c:
                from ui.screens.crafting_screen import CraftingScreen

                manager.switch(session, CraftingScreen())
                session.message = "Craft items."
            elif event.key == pygame.K_i:
                from ui.screens.inventory_screen import InventoryScreen

                manager.switch(session, InventoryScreen())
                session.message = "Open inventory."
            elif event.key == pygame.K_f:
                equipment = player.get(Equipment)
                if equipment is not None and equipment.ranged_mode in ("ammo", "weapon"):
                    from ui.screens.targeting_screen import TargetingScreen

                    manager.switch(session, TargetingScreen())
                    session.message = "Select a target for your thrown weapon."
                elif selected_spell and selected_spell.cast_style == "self_aoe":
                    session.queue_action(CastRanged(player, None), uses_turn=True)
                else:
                    from ui.screens.targeting_screen import TargetingScreen

                    manager.switch(session, TargetingScreen())
                    if selected_spell and selected_spell.cast_style == "channel_target":
                        session.message = "Select a target to channel your spell at."
                    else:
                        session.message = "Select a target for your spell."
            elif event.key in (pygame.K_UP, pygame.K_KP8):
                session.queue_action(Move(player, 0, -1), uses_turn=True)
            elif event.key in (pygame.K_DOWN, pygame.K_KP2):
                session.queue_action(Move(player, 0, 1), uses_turn=True)
            elif event.key in (pygame.K_LEFT, pygame.K_KP4):
                session.queue_action(Move(player, -1, 0), uses_turn=True)
            elif event.key in (pygame.K_RIGHT, pygame.K_KP6):
                session.queue_action(Move(player, 1, 0), uses_turn=True)
            elif event.key == pygame.K_KP7:
                session.queue_action(Move(player, -1, -1), uses_turn=True)
            elif event.key == pygame.K_KP9:
                session.queue_action(Move(player, 1, -1), uses_turn=True)
            elif event.key == pygame.K_KP1:
                session.queue_action(Move(player, -1, 1), uses_turn=True)
            elif event.key == pygame.K_KP3:
                session.queue_action(Move(player, 1, 1), uses_turn=True)
            elif event.key == pygame.K_ESCAPE:
                session.should_quit = True
