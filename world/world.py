from __future__ import annotations

from components.blocking import Blocking
from entities.entity import Entity
from engine.action_queue import ActionQueue

class World:
    def __init__(self, width: int = 40, height: int = 25):
        self.entities: list[Entity] = []
        self.player: Entity | None = None
        self.action_queue: ActionQueue | None = None
        self.width = width
        self.height = height
        self.tiles: list[list[bool]] = [[False for _ in range(width)] for _ in range(height)]

    def add(self, e: Entity) -> None:
        self.entities.append(e)

    def remove(self, e: Entity) -> None:
        self.entities.remove(e)

    def get_at(self, x: int, y: int) -> Entity | None:
        for e in self.entities:
            if e.x == x and e.y == y:
                return e
        return None

    def blocking_entity_at(self, x: int, y: int) -> Entity | None:
        for entity in self.entities:
            if entity.x != x or entity.y != y:
                continue
            if entity.has(Blocking):
                return entity
        return None

    def entities_at(self, x: int, y: int) -> list[Entity]:
        return [entity for entity in self.entities if entity.x == x and entity.y == y]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

    def tile_walkable(self, x: int, y: int) -> bool:
        return self.in_bounds(x, y) and self.tiles[y][x]

    def is_blocked(self, x: int, y: int) -> bool:
        if not self.tile_walkable(x, y):
            return True

        return self.blocking_entity_at(x, y) is not None

    def entities_with(self, component_type):
        for entity in self.entities:
            if entity.has(component_type):
                yield entity
