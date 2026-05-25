from __future__ import annotations
from typing import Type, TypeVar
from components.base import Component

T = TypeVar('T', bound=Component)

class Entity:
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        self._components: list[Component] = []

    def add(self, c: Component) -> None:
        self._components.append(c)

    def get(self, t: Type[T]) -> T | None:
        for c in self._components:
            if isinstance(c, t):
                return c
        return None

    def has(self, t: Type[T]) -> bool:
        return self.get(t) is not None
