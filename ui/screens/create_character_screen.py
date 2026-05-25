from __future__ import annotations

import pygame

from game_setup import CHARACTER_CATEGORIES, create_new_game, presets_by_category, targetable_enemies
from components.equipment import Equipment
from components.health import Health
from components.spellbook import SpellBook
from components.stats import Stats
from world.items import entity_label
from ui.screens.base import Screen, ScreenFlags
from ui.screens.explore_screen import ExploreScreen


class CreateCharacterScreen(Screen):
    def flags(self) -> ScreenFlags:
        return ScreenFlags(character_create_mode=True)

    def on_enter(self, session, manager) -> None:
        session.menu_category_index %= len(CHARACTER_CATEGORIES)
        categories = presets_by_category()
        current_category = CHARACTER_CATEGORIES[session.menu_category_index]
        options = categories.get(current_category, [])
        if options:
            session.menu_option_index %= len(options)
        else:
            session.menu_option_index = 0

    def handle_events(self, session, manager, events) -> None:
        categories = presets_by_category()
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            category = CHARACTER_CATEGORIES[session.menu_category_index % len(CHARACTER_CATEGORIES)]
            options = categories.get(category, [])

            if event.key == pygame.K_ESCAPE:
                from ui.screens.main_menu_screen import MainMenuScreen

                manager.switch(session, MainMenuScreen())
            elif event.key in (pygame.K_LEFT, pygame.K_KP4):
                session.menu_category_index = (session.menu_category_index - 1) % len(CHARACTER_CATEGORIES)
                session.menu_option_index = 0
            elif event.key in (pygame.K_RIGHT, pygame.K_KP6):
                session.menu_category_index = (session.menu_category_index + 1) % len(CHARACTER_CATEGORIES)
                session.menu_option_index = 0
            elif event.key in (pygame.K_UP, pygame.K_KP8):
                if options:
                    session.menu_option_index = (session.menu_option_index - 1) % len(options)
            elif event.key in (pygame.K_DOWN, pygame.K_KP2):
                if options:
                    session.menu_option_index = (session.menu_option_index + 1) % len(options)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and options:
                preset = options[session.menu_option_index % len(options)]
                world = create_new_game(preset, session.rng)
                session.world = world
                session.target_provider = lambda: targetable_enemies(world)
                session.message = "Explore the dungeon and clear the hostiles."
                session.state = ""
                session.needs_enemy_turn = False
                session.target_index = 0
                session.pickup_items = []
                session.pickup_index = 0
                session.equipment_slot_index = 0
                session.equipment_item_index = 0
                session.equipment_focus_slots = True
                manager.switch(session, ExploreScreen())

    def render(self, session, manager, screen, font, small_font, animations, projectiles) -> None:
        screen.fill((8, 12, 20))

        title = font.render("Create Character", True, (245, 245, 245))
        screen.blit(title, (40, 40))

        subtitle = small_font.render("Choose a class, then a starter.", True, (180, 186, 198))
        screen.blit(subtitle, (40, 84))

        left_width = 420
        right_x = left_width + 24
        right_width = screen.get_width() - right_x - 24

        left_panel = pygame.Rect(24, 24, left_width, screen.get_height() - 48)
        right_panel = pygame.Rect(right_x, 24, right_width, screen.get_height() - 48)
        pygame.draw.rect(screen, (14, 18, 28), left_panel, border_radius=10)
        pygame.draw.rect(screen, (14, 18, 28), right_panel, border_radius=10)
        pygame.draw.rect(screen, (58, 64, 78), left_panel, width=1, border_radius=10)
        pygame.draw.rect(screen, (58, 64, 78), right_panel, width=1, border_radius=10)

        categories = presets_by_category()
        category = CHARACTER_CATEGORIES[session.menu_category_index % len(CHARACTER_CATEGORIES)]

        for index, tab_name in enumerate(CHARACTER_CATEGORIES):
            selected_category = tab_name == category
            header = small_font.render(tab_name, True, (255, 220, 120) if selected_category else (200, 205, 214))
            screen.blit(header, (40 + index * 96, 148))

        options = categories.get(category, [])
        option_y = 190
        for option_index, preset in enumerate(options):
            selected = option_index == session.menu_option_index % len(options)
            color = (245, 245, 245) if selected else (160, 167, 180)
            label = font.render(preset.name, True, color)
            screen.blit(label, (40, option_y + option_index * 54))
            if selected:
                helper = small_font.render("Enter selects this starter", True, (160, 167, 180))
                screen.blit(helper, (40, option_y + option_index * 54 + 30))

        selected_preset = options[session.menu_option_index % len(options)] if options else None
        if selected_preset is None:
            return

        preview = selected_preset.builder()
        health = preview.get(Health)
        stats = preview.get(Stats)
        equipment = preview.get(Equipment)
        spellbook = preview.get(SpellBook)

        details_x = right_x + 20
        details_y = 44

        for text, text_font in (
            (selected_preset.name, font),
            (selected_preset.description, small_font),
            (f"HP {health.hp if health else 0}  STR {stats.strength if stats else 0}  EVA {stats.evasion if stats else 0}", small_font),
        ):
            for line in _wrap_text(text_font, text, right_width - 40):
                surface = text_font.render(line, True, (230, 232, 239) if text_font is font else (200, 205, 214))
                screen.blit(surface, (details_x, details_y))
                details_y += surface.get_height() + 4
            details_y += 6

        gear_title = small_font.render("Starting gear", True, (255, 220, 120))
        screen.blit(gear_title, (details_x, details_y))
        details_y += 24

        gear_lines: list[str] = []
        if equipment is not None:
            for slot, item in equipment.slots.items():
                if item is None:
                    continue
                gear_lines.append(f"{slot}: {entity_label(item)}")
        if spellbook is not None and spellbook.spells:
            gear_lines.append("Spells: " + ", ".join(spell.name for spell in spellbook.spells))
        if not gear_lines:
            gear_lines.append("None")

        for line in gear_lines:
            surface = small_font.render(line, True, (200, 205, 214))
            screen.blit(surface, (details_x, details_y))
            details_y += 22

        footer_lines = [
            "Left/Right switch classes",
            "Up/Down switch starters",
            "Enter starts the run",
            "Esc returns to the main menu",
        ]
        footer_y = screen.get_height() - 124
        for text in footer_lines:
            surface = small_font.render(text, True, (160, 167, 180))
            screen.blit(surface, (40, footer_y))
            footer_y += 22


def _wrap_text(font: pygame.font.Font, text: str, max_width: int) -> list[str]:
    words = text.split()
    if not words:
        return [""]

    lines: list[str] = []
    current = words[0]
    for word in words[1:]:
        candidate = f"{current} {word}"
        if font.size(candidate)[0] <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines