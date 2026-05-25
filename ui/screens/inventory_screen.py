from __future__ import annotations

import pygame

from actions.use_item import UseItem
from components.ammo import Ammo
from components.inventory import Inventory
from components.equippable import Equippable
from components.material import Material
from components.spellpage import SpellPage
from ui.screens.base import WorldScreen, ScreenFlags
from ui.selection import cycle_index
from world.items import entity_label


class InventoryScreen(WorldScreen):
    def flags(self) -> ScreenFlags:
        return ScreenFlags(inventory_menu_mode=True)

    def on_enter(self, session, manager) -> None:
        self.refresh(session)

    def refresh(self, session) -> None:
        player = session.world.player if session.world else None
        if player is None:
            return

        inventory = player.get(Inventory)
        if inventory is None:
            session.inventory_items = []
            return

        session.inventory_items = _sorted_inventory_items(list(inventory.items))
        if session.inventory_items:
            session.inventory_index %= len(session.inventory_items)

    def handle_events(self, session, manager, events) -> None:
        player = session.world.player
        if player is None:
            return

        self.refresh(session)
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key == pygame.K_ESCAPE:
                from ui.screens.explore_screen import ExploreScreen

                session.message = "Inventory closed."
                manager.switch(session, ExploreScreen())
            elif not session.inventory_items:
                session.message = "Inventory is empty."
            elif event.key in (pygame.K_DOWN, pygame.K_KP2, pygame.K_z, pygame.K_TAB):
                session.inventory_index = cycle_index(session.inventory_index, 1, len(session.inventory_items))
            elif event.key in (pygame.K_UP, pygame.K_KP8):
                session.inventory_index = cycle_index(session.inventory_index, -1, len(session.inventory_items))
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                item = session.inventory_items[session.inventory_index]
                if item.get(SpellPage) is None:
                    session.message = f"{entity_label(item)} cannot be used."
                    continue
                session.queue_action(UseItem(player, item))
                self.refresh(session)

    def render(self, session, manager, screen, font, small_font, animations, projectiles) -> None:
        super().render(session, manager, screen, font, small_font, animations, projectiles)

        overlay = pygame.Surface((620, 320), pygame.SRCALPHA)
        overlay.fill((10, 12, 18, 230))
        pygame.draw.rect(overlay, (58, 64, 78), overlay.get_rect(), width=1, border_radius=8)

        overlay.blit(font.render("Inventory", True, (245, 245, 245)), (16, 14))
        overlay.blit(small_font.render("Enter uses spell pages", True, (170, 176, 188)), (16, 50))

        y = 84
        flat_index = 0
        for section_name in ("weapons", "armor", "spell pages", "crafting materials", "other"):
            section_items = [item for item in session.inventory_items if _inventory_section(item) == section_name]
            if not section_items:
                continue

            overlay.blit(small_font.render(section_name.title(), True, (255, 220, 120)), (16, y))
            y += 24
            for item in section_items:
                selected = flat_index == session.inventory_index % len(session.inventory_items) if session.inventory_items else False
                color = (245, 245, 245) if selected else (170, 176, 188)
                overlay.blit(small_font.render(f"{'> ' if selected else '  '}{_inventory_label(item)}", True, color), (24, y))
                y += 24
                flat_index += 1
            y += 6

        overlay.blit(small_font.render("Up/Down choose, Enter use spell pages, Esc close", True, (170, 176, 188)), (16, 282))
        screen.blit(overlay, (24, 24))


def _sorted_inventory_items(items: list) -> list:
    section_order = {"weapons": 0, "armor": 1, "spell pages": 2, "crafting materials": 3, "other": 4}
    return sorted(items, key=lambda item: (section_order[_inventory_section(item)], _inventory_label(item).lower()))


def _inventory_section(item) -> str:
    if item.get(SpellPage) is not None:
        return "spell pages"

    if item.get(Material) is not None:
        return "crafting materials"

    equippable = item.get(Equippable)
    if equippable is not None:
        if equippable.slot in ("head", "torso", "legs", "feet", "offhand"):
            return "armor"
        return "weapons"

    ammo = item.get(Ammo)
    if ammo is not None:
        return "weapons"

    return "other"


def _inventory_label(item) -> str:
    name = entity_label(item)
    if item.get(SpellPage) is not None:
        page = item.get(SpellPage)
        return f"Spell Page ({page.spell.name})" if page is not None else "Spell Page"
    return name
