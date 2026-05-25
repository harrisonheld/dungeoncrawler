from __future__ import annotations

from actions.equip_item import EquipItem
from components.equipment import EQUIPMENT_SLOTS
from ui.screens.base import Screen, ScreenFlags
from ui.selection import cycle_index
from world.items import equippable_items_for_player


class EquipmentScreen(Screen):
    def flags(self) -> ScreenFlags:
        return ScreenFlags(equipment_menu_mode=True)

    def handle_intent(self, session, manager, intent) -> None:
        if intent is None:
            return

        player = session.world.player
        if player is None:
            return

        if intent.target_cancel:
            from ui.screens.explore_screen import ExploreScreen

            session.message = "Equipment closed."
            manager.switch(session, ExploreScreen())
            return

        if intent.menu_left:
            session.equipment_focus_slots = True
            return

        if intent.menu_right:
            session.equipment_focus_slots = False
            return

        if intent.cycle_spell:
            session.equipment_focus_slots = not session.equipment_focus_slots
            return

        candidates = equippable_items_for_player(session.world, player)
        if session.equipment_focus_slots:
            if intent.target_next:
                session.equipment_slot_index = cycle_index(session.equipment_slot_index, 1, len(EQUIPMENT_SLOTS))
            elif intent.target_prev:
                session.equipment_slot_index = cycle_index(session.equipment_slot_index, -1, len(EQUIPMENT_SLOTS))
            elif intent.target_confirm and candidates:
                session.equipment_focus_slots = False
            return

        if candidates:
            if intent.target_next or intent.cycle_spell:
                session.equipment_item_index = cycle_index(session.equipment_item_index, 1, len(candidates))
                return
            if intent.target_prev:
                session.equipment_item_index = cycle_index(session.equipment_item_index, -1, len(candidates))
                return
            if intent.target_confirm:
                slot = EQUIPMENT_SLOTS[session.equipment_slot_index % len(EQUIPMENT_SLOTS)]
                item = candidates[session.equipment_item_index]
                session.queue_action(EquipItem(player, item, slot))
                candidates_after = equippable_items_for_player(session.world, player)
                if candidates_after:
                    session.equipment_item_index %= len(candidates_after)
                return

        if intent.target_confirm:
            session.message = "Nothing equippable is available."
