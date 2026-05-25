from dataclasses import dataclass

from components.base import Component
from entities.entity import Entity
from components.spellbook import Spell


@dataclass
class Channeling(Component):
    spell: Spell
    target: Entity
    turns_remaining: int
    origin_x: int
    origin_y: int
