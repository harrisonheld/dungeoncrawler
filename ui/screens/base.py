from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from entities.entity import Entity


@dataclass(frozen=True)
class ScreenFlags:
    main_menu_mode: bool = False
    character_create_mode: bool = False
    look_mode: bool = False
    targeting_mode: bool = False
    spell_menu_mode: bool = False
    pickup_menu_mode: bool = False
    equipment_menu_mode: bool = False
    crafting_menu_mode: bool = False
    inventory_menu_mode: bool = False


@dataclass(frozen=True)
class ScreenRenderPayload:
    target_entity: Entity | None
    target_x: int
    target_y: int
    target_free_mode: bool
    look_x: int
    look_y: int
    look_mode: bool
    targeting_mode: bool
    pickup_menu_mode: bool
    pickup_items: list[Entity]
    pickup_index: int
    equipment_menu_mode: bool
    equipment_slot_index: int
    equipment_item_index: int
    equipment_focus_slots: bool
    spell_menu_mode: bool
    crafting_menu_mode: bool
    inventory_menu_mode: bool
    message_log: list[str]
    message: str
    state: str


class Screen:
    def flags(self) -> ScreenFlags:
        return ScreenFlags()

    def on_enter(self, session, manager) -> None:
        pass

    def handle_events(self, session, manager, events: list[pygame.event.Event]) -> None:
        pass

    def refresh(self, session) -> None:
        pass

    def render_payload(self, session) -> ScreenRenderPayload:
        flags = self.flags()
        targets = session.targets()
        target_entity = None
        target_x = session.target_x
        target_y = session.target_y
        if flags.targeting_mode and targets:
            session.target_index %= len(targets)
            target_entity = targets[session.target_index]
            target_x = target_entity.x
            target_y = target_entity.y

        return ScreenRenderPayload(
            target_entity=target_entity,
            target_x=target_x,
            target_y=target_y,
            target_free_mode=session.target_free_mode,
            look_x=session.look_x,
            look_y=session.look_y,
            look_mode=flags.look_mode,
            targeting_mode=flags.targeting_mode,
            pickup_menu_mode=flags.pickup_menu_mode,
            pickup_items=session.pickup_items,
            pickup_index=session.pickup_index,
            equipment_menu_mode=flags.equipment_menu_mode,
            equipment_slot_index=session.equipment_slot_index,
            equipment_item_index=session.equipment_item_index,
            equipment_focus_slots=session.equipment_focus_slots,
            spell_menu_mode=flags.spell_menu_mode,
            crafting_menu_mode=flags.crafting_menu_mode,
            inventory_menu_mode=flags.inventory_menu_mode,
            message_log=session.message_log,
            message=session.message,
            state=session.state,
        )

    def render(self, session, manager, screen, font, small_font, animations, projectiles) -> None:
        pass


class WorldScreen(Screen):
    def render(self, session, manager, screen, font, small_font, animations, projectiles) -> None:
        import ui.rendering as ui_rendering

        if session.world is None:
            return

        ui_rendering.render_world(screen, font, small_font, session.world, animations, projectiles, self.render_payload(session))
