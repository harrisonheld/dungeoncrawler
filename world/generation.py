from __future__ import annotations

from dataclasses import dataclass
import random

from world.world import World


@dataclass
class Room:
    x1: int
    y1: int
    x2: int
    y2: int

    @property
    def center(self) -> tuple[int, int]:
        return ((self.x1 + self.x2) // 2, (self.y1 + self.y2) // 2)

    def intersects(self, other: "Room") -> bool:
        return not (
            self.x2 < other.x1 - 1
            or self.x1 > other.x2 + 1
            or self.y2 < other.y1 - 1
            or self.y1 > other.y2 + 1
        )


def _carve_room(world: World, room: Room) -> None:
    for y in range(room.y1, room.y2 + 1):
        for x in range(room.x1, room.x2 + 1):
            world.tiles[y][x] = True


def _carve_h_tunnel(world: World, x1: int, x2: int, y: int) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        world.tiles[y][x] = True


def _carve_v_tunnel(world: World, y1: int, y2: int, x: int) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        world.tiles[y][x] = True


def generate_dungeon(world: World, rng: random.Random, room_count: int = 8) -> tuple[tuple[int, int], list[tuple[int, int]]]:
    for y in range(world.height):
        for x in range(world.width):
            world.tiles[y][x] = False

    rooms: list[Room] = []
    enemy_spawns: list[tuple[int, int]] = []

    for _ in range(room_count * 4):
        if len(rooms) >= room_count:
            break

        w = rng.randint(5, 9)
        h = rng.randint(5, 8)
        x = rng.randint(1, world.width - w - 2)
        y = rng.randint(1, world.height - h - 2)
        room = Room(x, y, x + w - 1, y + h - 1)

        if any(room.intersects(other) for other in rooms):
            continue

        _carve_room(world, room)
        if rooms:
            prev_x, prev_y = rooms[-1].center
            new_x, new_y = room.center
            if rng.random() < 0.5:
                _carve_h_tunnel(world, prev_x, new_x, prev_y)
                _carve_v_tunnel(world, prev_y, new_y, new_x)
            else:
                _carve_v_tunnel(world, prev_y, new_y, prev_x)
                _carve_h_tunnel(world, prev_x, new_x, new_y)

        rooms.append(room)

    if not rooms:
        raise RuntimeError("Dungeon generation failed")

    player_start = rooms[0].center
    for room in rooms[1:]:
        enemy_spawns.append(room.center)

    return player_start, enemy_spawns