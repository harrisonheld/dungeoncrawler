from __future__ import annotations

import pygame

from ui.screens.base import WorldScreen, ScreenFlags


class LookScreen(WorldScreen):
    def flags(self) -> ScreenFlags:
        return ScreenFlags(look_mode=True)

    def on_enter(self, session, manager) -> None:
        if session.world is None or session.world.player is None:
            return

        session.look_x = session.world.player.x
        session.look_y = session.world.player.y

    def handle_events(self, session, manager, events) -> None:
        if session.world is None or session.world.player is None:
            return

        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key in (pygame.K_ESCAPE, pygame.K_l):
                from ui.screens.explore_screen import ExploreScreen

                session.message = "Look closed."
                manager.switch(session, ExploreScreen())
            elif event.key in (pygame.K_UP, pygame.K_KP8):
                session.look_y = max(0, min(session.world.height - 1, session.look_y - 1))
            elif event.key in (pygame.K_DOWN, pygame.K_KP2):
                session.look_y = max(0, min(session.world.height - 1, session.look_y + 1))
            elif event.key in (pygame.K_LEFT, pygame.K_KP4):
                session.look_x = max(0, min(session.world.width - 1, session.look_x - 1))
            elif event.key in (pygame.K_RIGHT, pygame.K_KP6):
                session.look_x = max(0, min(session.world.width - 1, session.look_x + 1))
