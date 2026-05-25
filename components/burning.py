from dataclasses import dataclass

from components.base import Component


@dataclass
class Burning(Component):
    turns_remaining: int
    damage_per_turn: int
