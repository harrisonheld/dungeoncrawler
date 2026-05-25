from __future__ import annotations

import pygame

from actions.craft_item import CraftItem
from ui.screens.base import WorldScreen, ScreenFlags
from ui.selection import cycle_index
from world.crafting import CRAFTING_RECIPES


class CraftingScreen(WorldScreen):
    def flags(self) -> ScreenFlags:
        return ScreenFlags(crafting_menu_mode=True)

    def on_enter(self, session, manager) -> None:
        session.menu_index %= len(CRAFTING_RECIPES)

    def handle_events(self, session, manager, events) -> None:
        player = session.world.player
        if player is None:
            return

        recipes = CRAFTING_RECIPES
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key == pygame.K_ESCAPE:
                from ui.screens.explore_screen import ExploreScreen

                session.message = "Crafting closed."
                manager.switch(session, ExploreScreen())
            elif event.key in (pygame.K_DOWN, pygame.K_KP2, pygame.K_TAB, pygame.K_z):
                session.menu_index = cycle_index(session.menu_index, 1, len(recipes))
            elif event.key in (pygame.K_UP, pygame.K_KP8):
                session.menu_index = cycle_index(session.menu_index, -1, len(recipes))
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                recipe = recipes[session.menu_index % len(recipes)]
                session.queue_action(CraftItem(player, recipe))

    def render(self, session, manager, screen, font, small_font, animations, projectiles) -> None:
        super().render(session, manager, screen, font, small_font, animations, projectiles)

        overlay = pygame.Surface((620, 360), pygame.SRCALPHA)
        overlay.fill((10, 12, 18, 230))
        pygame.draw.rect(overlay, (58, 64, 78), overlay.get_rect(), width=1, border_radius=8)

        title = font.render("Crafting", True, (245, 245, 245))
        overlay.blit(title, (16, 14))

        overlay.blit(small_font.render("Enter crafts the selected recipe", True, (170, 176, 188)), (16, 52))
        overlay.blit(small_font.render("Up/Down choose, Esc close", True, (170, 176, 188)), (16, 74))

        y = 106
        for index, recipe in enumerate(CRAFTING_RECIPES):
            selected = index == session.menu_index % len(CRAFTING_RECIPES)
            color = (245, 245, 245) if selected else (170, 176, 188)
            overlay.blit(small_font.render(recipe.name, True, color), (16, y))
            overlay.blit(small_font.render(_recipe_inputs(recipe), True, (150, 158, 170)), (220, y))
            overlay.blit(small_font.render(recipe.description, True, (130, 138, 150)), (220, y + 18))
            y += 58

        screen.blit(overlay, (24, 24))


def _recipe_inputs(recipe) -> str:
    parts: list[str] = []
    for ingredient in recipe.inputs:
        parts.append(f"{ingredient.amount} {ingredient.kind}")
    return " + ".join(parts) + " ->"