from __future__ import annotations

from actions.select_fireable import SelectFireable
from ui.screens.base import Screen, ScreenFlags


class RangedMenuScreen(Screen):
    def flags(self) -> ScreenFlags:
        return ScreenFlags(spell_menu_mode=True)

    def handle_intent(self, session, manager, intent) -> None:
        if intent is None:
            return

        if intent.target_cancel or intent.target_confirm or intent.open_spell_menu:
            from ui.screens.explore_screen import ExploreScreen

            session.message = "Selection closed."
            manager.switch(session, ExploreScreen())
            return

        if intent.cycle_spell or intent.target_next or intent.target_prev:
            player = session.world.player
            if player is None:
                return
            step = -1 if intent.target_prev else 1
            session.queue_action(SelectFireable(player, step))
