from __future__ import annotations

import pygame

from actions.select_fireable import SelectFireable
from ui.screens.base import WorldScreen, ScreenFlags


class RangedMenuScreen(WorldScreen):
    def flags(self) -> ScreenFlags:
        return ScreenFlags(spell_menu_mode=True)

    def handle_events(self, session, manager, events) -> None:
        player = session.world.player
        if player is None:
            return

        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
                from ui.screens.explore_screen import ExploreScreen

                session.message = "Selection closed."
                manager.switch(session, ExploreScreen())
                continue

            if event.key in (pygame.K_UP, pygame.K_KP8, pygame.K_DOWN, pygame.K_KP2, pygame.K_TAB):
                step = -1 if event.key in (pygame.K_UP, pygame.K_KP8) else 1
                session.queue_action(SelectFireable(player, step))
