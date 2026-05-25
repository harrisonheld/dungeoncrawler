from dataclasses import dataclass

from components.base import Component


@dataclass
class Material(Component):
    kind: str
    quantity: int = 1