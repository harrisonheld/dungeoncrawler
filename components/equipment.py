from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from components.base import Component

if TYPE_CHECKING:
    from entities.entity import Entity


EQUIPMENT_SLOTS = ("head", "torso", "legs", "feet", "mainhand", "offhand")


def _default_slots() -> dict[str, Entity | None]:
    return {slot: None for slot in EQUIPMENT_SLOTS}


@dataclass
class Equipment(Component):
    slots: dict[str, Entity | None] = field(default_factory=_default_slots)
    selected_ammo_index: int = 0
    ranged_selection_index: int = 0
    ranged_mode: str = "spell"
