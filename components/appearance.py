from dataclasses import dataclass

from components.base import Component


@dataclass
class Appearance(Component):
    glyph: str
    color: tuple[int, int, int]
