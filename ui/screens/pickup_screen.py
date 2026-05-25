from __future__ import annotations

import pygame

from actions.pickup_item import PickupItem
from ui.screens.base import WorldScreen, ScreenFlags
from ui.selection import cycle_index
from world.items import ground_items_at


class PickupScreen(WorldScreen):
    def flags(self) -> ScreenFlags:
        return ScreenFlags(pickup_menu_mode=True)

    def on_enter(self, session, manager) -> None:
        self.refresh(session)

    def refresh(self, session) -> None:
        if session.world is None:
            return

        player = session.world.player
        if player is None:
            return
        session.pickup_items = ground_items_at(session.world, player.x, player.y)
        if session.pickup_items:
            session.pickup_index %= len(session.pickup_items)

    def handle_events(self, session, manager, events) -> None:
        player = session.world.player
        if player is None:
            return

        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key == pygame.K_ESCAPE:
                from ui.screens.explore_screen import ExploreScreen

                session.message = "Pickup cancelled."
                manager.switch(session, ExploreScreen())
            elif not session.pickup_items:
                session.message = "There is nothing to pick up."
            elif event.key in (pygame.K_DOWN, pygame.K_KP2, pygame.K_z):
                session.pickup_index = cycle_index(session.pickup_index, 1, len(session.pickup_items))
            elif event.key in (pygame.K_UP, pygame.K_KP8):
                session.pickup_index = cycle_index(session.pickup_index, -1, len(session.pickup_items))
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                item = session.pickup_items[session.pickup_index]
                session.queue_action(PickupItem(player, item))
                session.pickup_items = ground_items_at(session.world, player.x, player.y)
                if session.pickup_items:
                    session.pickup_index %= len(session.pickup_items)
