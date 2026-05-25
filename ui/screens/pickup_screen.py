from __future__ import annotations

from actions.pickup_item import PickupItem
from ui.screens.base import Screen, ScreenFlags
from ui.selection import cycle_index
from world.items import ground_items_at


class PickupScreen(Screen):
    def flags(self) -> ScreenFlags:
        return ScreenFlags(pickup_menu_mode=True)

    def on_enter(self, session, manager) -> None:
        player = session.world.player
        if player is None:
            return
        session.pickup_items = ground_items_at(session.world, player.x, player.y)
        if session.pickup_items:
            session.pickup_index %= len(session.pickup_items)

    def handle_intent(self, session, manager, intent) -> None:
        if intent is None:
            return

        player = session.world.player
        if player is None:
            return

        if intent.target_cancel:
            from ui.screens.explore_screen import ExploreScreen

            session.message = "Pickup cancelled."
            manager.switch(session, ExploreScreen())
            return

        if not session.pickup_items:
            session.message = "There is nothing to pick up."
            return

        if intent.target_next or intent.cycle_spell:
            session.pickup_index = cycle_index(session.pickup_index, 1, len(session.pickup_items))
            return

        if intent.target_prev:
            session.pickup_index = cycle_index(session.pickup_index, -1, len(session.pickup_items))
            return

        if intent.target_confirm:
            item = session.pickup_items[session.pickup_index]
            session.queue_action(PickupItem(player, item))
            session.pickup_items = ground_items_at(session.world, player.x, player.y)
            if session.pickup_items:
                session.pickup_index %= len(session.pickup_items)
