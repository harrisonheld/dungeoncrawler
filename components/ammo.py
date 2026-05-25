from dataclasses import dataclass

from components.base import Component


@dataclass
class Ammo(Component):
    kind: str
    quantity: int = 1
    damage: int = 1
    range: int = 4
    glyph: str = "~"
    color: tuple[int, int, int] = (200, 200, 120)
    radius: int = 0
    cast_style: str = "ammo"
    bleed_turns: int = 0
    bleed_stacks: int = 0
    bleed_damage_per_stack: int = 1
