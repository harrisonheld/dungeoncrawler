from __future__ import annotations

import pygame

from ui.screens.base import Screen, ScreenFlags
from ui.screens.create_character_screen import CreateCharacterScreen


class MainMenuScreen(Screen):
    def flags(self) -> ScreenFlags:
        return ScreenFlags(main_menu_mode=True)

    def on_enter(self, session, manager) -> None:
        session.menu_index %= 2

    def handle_events(self, session, manager, events) -> None:
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key in (pygame.K_UP, pygame.K_KP8):
                session.menu_index = (session.menu_index - 1) % 2
            elif event.key in (pygame.K_DOWN, pygame.K_KP2):
                session.menu_index = (session.menu_index + 1) % 2
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                if session.menu_index == 0:
                    manager.switch(session, CreateCharacterScreen())
                else:
                    session.should_quit = True
            elif event.key == pygame.K_ESCAPE:
                session.should_quit = True

    def render(self, session, manager, screen, font, small_font, animations, projectiles) -> None:
        screen.fill((10, 12, 18))

        title = font.render("Roguelike", True, (245, 245, 245))
        title_rect = title.get_rect(center=(screen.get_width() // 2, 96))
        screen.blit(title, title_rect)

        subtitle = small_font.render("Press New Game to create a character", True, (180, 186, 198))
        subtitle_rect = subtitle.get_rect(center=(screen.get_width() // 2, 136))
        screen.blit(subtitle, subtitle_rect)

        options = ["New Game", "Quit"]
        for index, option in enumerate(options):
            selected = index == session.menu_index % len(options)
            color = (245, 245, 245) if selected else (160, 167, 180)
            label = font.render(option, True, color)
            label_rect = label.get_rect(center=(screen.get_width() // 2, 240 + index * 52))
            screen.blit(label, label_rect)

        hint = small_font.render("Use Up/Down and Enter", True, (160, 167, 180))
        hint_rect = hint.get_rect(center=(screen.get_width() // 2, 380))
        screen.blit(hint, hint_rect)
