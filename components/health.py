from dataclasses import dataclass
from components.base import Component

@dataclass
class Health(Component):
    max_hp: int
    hp: int
