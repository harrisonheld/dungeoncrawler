from dataclasses import dataclass

from components.base import Component


@dataclass
class Hostile(Component):
    chase_range: int = 12
