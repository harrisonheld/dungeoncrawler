from collections import deque

from actions.attack import Attack
from actions.move import Move
from components.hostile import Hostile


def _next_step(world, start: tuple[int, int], goal: tuple[int, int]) -> tuple[int, int] | None:
    if start == goal:
        return None

    frontier = deque([start])
    came_from: dict[tuple[int, int], tuple[int, int] | None] = {start: None}

    while frontier:
        x, y = frontier.popleft()
        if (x, y) == goal:
            break

        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx = x + dx
            ny = y + dy
            if (nx, ny) in came_from:
                continue
            if not world.tile_walkable(nx, ny) and (nx, ny) != goal:
                continue
            occupant = world.blocking_entity_at(nx, ny)
            if occupant is not None and (nx, ny) != goal:
                continue
            came_from[(nx, ny)] = (x, y)
            frontier.append((nx, ny))

    if goal not in came_from:
        return None

    current = goal
    while came_from[current] != start:
        previous = came_from[current]
        if previous is None:
            return None
        current = previous

    return current


def choose_action(entity, world):
    if entity not in world.entities or not entity.has(Hostile):
        return None

    player = world.player
    if player is None or player not in world.entities:
        return None

    dx = player.x - entity.x
    dy = player.y - entity.y

    if abs(dx) + abs(dy) == 1:
        return Attack(entity, player)

    hostile = entity.get(Hostile)
    if hostile and max(abs(dx), abs(dy)) > hostile.chase_range:
        return None

    step = _next_step(world, (entity.x, entity.y), (player.x, player.y))
    if step is None:
        return None

    return Move(entity, step[0] - entity.x, step[1] - entity.y)
