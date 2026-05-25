from dataclasses import dataclass

from components.base import Component


@dataclass
class Name(Component):
    value: str
