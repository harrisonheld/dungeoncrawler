from dataclasses import dataclass
from components.base import Component

@dataclass
class Stats(Component):
    strength: int
    evasion: int = 0
