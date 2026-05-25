from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from ui.input import PlayerIntent

if TYPE_CHECKING:
    from entities.entity import Entity


@dataclass(frozen=True)
class ScreenFlags:
    targeting_mode: bool = False
    spell_menu_mode: bool = False
    pickup_menu_mode: bool = False
    equipment_menu_mode: bool = False


@dataclass(frozen=True)
class ScreenRenderPayload:
    target_entity: Entity | None
    targeting_mode: bool
    pickup_menu_mode: bool
    pickup_items: list[Entity]
    pickup_index: int
    equipment_menu_mode: bool
    equipment_slot_index: int
    equipment_item_index: int
    equipment_focus_slots: bool
    spell_menu_mode: bool
    message: str
    state: str


class Screen:
    def flags(self) -> ScreenFlags:
        return ScreenFlags()

    def on_enter(self, session, manager) -> None:
        pass

    def handle_intent(self, session, manager, intent: PlayerIntent | None) -> None:
        pass

    def render_payload(self, session) -> ScreenRenderPayload:
        flags = self.flags()
        targets = session.targets()
        target_entity = None
        if flags.targeting_mode and targets:
            session.target_index %= len(targets)
            target_entity = targets[session.target_index]

        return ScreenRenderPayload(
            target_entity=target_entity,
            targeting_mode=flags.targeting_mode,
            pickup_menu_mode=flags.pickup_menu_mode,
            pickup_items=session.pickup_items,
            pickup_index=session.pickup_index,
            equipment_menu_mode=flags.equipment_menu_mode,
            equipment_slot_index=session.equipment_slot_index,
            equipment_item_index=session.equipment_item_index,
            equipment_focus_slots=session.equipment_focus_slots,
            spell_menu_mode=flags.spell_menu_mode,
            message=session.message,
            state=session.state,
        )
