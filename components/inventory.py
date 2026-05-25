from dataclasses import dataclass, field
from components.base import Component
from entities.entity import Entity

@dataclass
class Inventory(Component):
    items: list[Entity] = field(default_factory=list)
