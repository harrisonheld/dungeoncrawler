from __future__ import annotations

from actions.cast_ranged import CastRanged
from actions.move import Move
from actions.pickup_item import PickupItem
from components.equipment import Equipment
from components.spellbook import SpellBook
from ui.screens.base import Screen
from world.items import equippable_items_for_player, ground_items_at


class ExploreScreen(Screen):
    def handle_intent(self, session, manager, intent) -> None:
        if intent is None:
            return

        player = session.world.player
        if player is None or player not in session.world.entities:
            return

        spellbook = player.get(SpellBook)
        selected_spell = spellbook.current() if spellbook else None

        if intent.wait:
            session.queue_action(Move(player, 0, 0), uses_turn=True)
            return

        if intent.open_spell_menu:
            from ui.screens.ranged_menu_screen import RangedMenuScreen

            manager.switch(session, RangedMenuScreen())
            session.message = "Ranged menu opened."
            return

        if intent.open_pickup_menu:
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
            return

        if intent.open_equipment_menu:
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
            return

        if intent.cast_ranged:
            equipment = player.get(Equipment)
            if equipment is not None and equipment.ranged_mode in ("ammo", "weapon"):
                from ui.screens.targeting_screen import TargetingScreen

                manager.switch(session, TargetingScreen())
                session.message = "Select a target for your thrown weapon."
                return

            if selected_spell and selected_spell.cast_style == "self_aoe":
                session.queue_action(CastRanged(player, None), uses_turn=True)
                return

            from ui.screens.targeting_screen import TargetingScreen

            manager.switch(session, TargetingScreen())
            if selected_spell and selected_spell.cast_style == "channel_target":
                session.message = "Select a target to channel your spell at."
            else:
                session.message = "Select a target for your spell."
            return

        if intent.dx or intent.dy:
            session.queue_action(Move(player, intent.dx, intent.dy), uses_turn=True)
