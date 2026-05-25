from __future__ import annotations

from ui.screens.base import Screen, ScreenFlags, ScreenRenderPayload


class ScreenManager:
    def __init__(self, initial: Screen):
        self.current = initial

    def switch(self, session, screen: Screen) -> None:
        self.current = screen
        self.current.on_enter(session, self)

    def handle_events(self, session, events) -> None:
        self.current.handle_events(session, self, events)

    def refresh(self, session) -> None:
        self.current.refresh(session)

    def render(self, session, screen, font, small_font, animations, projectiles) -> None:
        self.current.render(session, self, screen, font, small_font, animations, projectiles)

    def flags(self) -> ScreenFlags:
        return self.current.flags()

    def render_payload(self, session) -> ScreenRenderPayload:
        return self.current.render_payload(session)
