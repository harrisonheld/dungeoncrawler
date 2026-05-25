from dataclasses import dataclass

from components.base import Component


@dataclass
class Bleeding(Component):
    turns_remaining: int
    stacks: int = 1
    damage_per_stack: int = 1

    @property
    def damage_per_turn(self) -> int:
        return self.stacks * self.damage_per_stack