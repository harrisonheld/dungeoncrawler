from __future__ import annotations

from ui.screens.base import Screen, ScreenFlags, ScreenRenderPayload


class ScreenManager:
    def __init__(self, initial: Screen):
        self.current = initial

    def switch(self, session, screen: Screen) -> None:
        self.current = screen
        self.current.on_enter(session, self)

    def handle_intent(self, session, intent) -> None:
        self.current.handle_intent(session, self, intent)

    def flags(self) -> ScreenFlags:
        return self.current.flags()

    def render_payload(self, session) -> ScreenRenderPayload:
        return self.current.render_payload(session)
