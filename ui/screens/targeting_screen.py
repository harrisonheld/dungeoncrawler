from __future__ import annotations

from actions.cast_ranged import CastRanged
from ui.screens.base import Screen, ScreenFlags


class TargetingScreen(Screen):
    def flags(self) -> ScreenFlags:
        return ScreenFlags(targeting_mode=True)

    def handle_intent(self, session, manager, intent) -> None:
        if intent is None:
            return

        targets = session.targets()
        if targets:
            session.target_index %= len(targets)
        else:
            session.target_index = 0

        if intent.target_cancel:
            from ui.screens.explore_screen import ExploreScreen

            session.message = "Targeting cancelled."
            manager.switch(session, ExploreScreen())
            return

        if intent.target_next and targets:
            session.target_index = (session.target_index + 1) % len(targets)
            return

        if intent.target_prev and targets:
            session.target_index = (session.target_index - 1) % len(targets)
            return

        if intent.target_confirm and targets:
            player = session.world.player
            if player is None:
                return

            target = targets[session.target_index]
            session.queue_action(CastRanged(player, target), uses_turn=True)

            from ui.screens.explore_screen import ExploreScreen

            manager.switch(session, ExploreScreen())
