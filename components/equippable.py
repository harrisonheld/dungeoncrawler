from dataclasses import dataclass

from components.base import Component


@dataclass
class Equippable(Component):
    slot: str
    melee_damage_bonus: int = 0
    armor_bonus: int = 0
    ammo_kind: str | tuple[str, ...] | list[str] | None = None
    allowed_slots: tuple[str, ...] | None = None
    bleed_turns: int = 0
    bleed_stacks: int = 0
    bleed_damage_per_stack: int = 1
