from __future__ import annotations

from dataclasses import dataclass

from components.item import Item
from components.spellbook import Spell as RangedOption
from actions.result import AnimationEvent


def magic_bolt() -> RangedOption:
    return RangedOption(name="Magic Bolt", damage=4, range=8)


def flame_wheel() -> RangedOption:
    return RangedOption(
        name="Flame Wheel",
        damage=3,
        range=0,
        glyph="~",
        color=(255, 140, 70),
        kind="spell",
        cast_style="self_aoe",
        radius=1,
        burn_turns=3,
        burn_damage=1,
    )


def sunder_mind() -> RangedOption:
    return RangedOption(
        name="Sunder Mind",
        damage=12,
        range=7,
        glyph="~",
        color=(170, 90, 255),
        kind="spell",
        cast_style="channel_target",
        channel_turns=3,
    )


@dataclass(frozen=True)
class ProjectilePath:
    path: list[tuple[int, int]]
    glyph: str
    color: tuple[int, int, int]
    duration_ms: int = 280


def trace_line(start: tuple[int, int], end: tuple[int, int]) -> list[tuple[int, int]]:
    x1, y1 = start
    x2, y2 = end
    points: list[tuple[int, int]] = []

    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    sx = 1 if x1 < x2 else -1
    sy = 1 if y1 < y2 else -1
    err = dx - dy

    while True:
        points.append((x1, y1))
        if x1 == x2 and y1 == y2:
            break

        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x1 += sx
        if e2 < dx:
            err += dx
            y1 += sy

    return points


def radius_animation_events(
    center_x: int,
    center_y: int,
    radius: int,
    world,
    center_glyph: str = "*",
    ring_glyph: str = "~",
    center_color: tuple[int, int, int] = (255, 255, 255),
    ring_color: tuple[int, int, int] = (255, 255, 255),
    duration_ms: int = 240,
) -> list[AnimationEvent]:
    events: list[AnimationEvent] = []
    if radius < 0:
        return events

    for distance in range(radius + 1):
        glyph = center_glyph if distance == 0 else ring_glyph
        color = center_color if distance == 0 else ring_color
        for x, y in shell_positions(center_x, center_y, distance):
            if world is not None and not world.in_bounds(x, y):
                continue
            events.append(AnimationEvent(x, y, glyph, color, duration_ms))

    return events


def shell_positions(center_x: int, center_y: int, radius: int) -> list[tuple[int, int]]:
    if radius == 0:
        return [(center_x, center_y)]

    points: list[tuple[int, int]] = []
    for dx in range(-radius, radius + 1):
        for dy in range(-radius, radius + 1):
            if max(abs(dx), abs(dy)) != radius:
                continue
            points.append((center_x + dx, center_y + dy))
    return points


def path_is_clear(world, caster, target) -> bool:
    path = trace_line((caster.x, caster.y), (target.x, target.y))

    for x, y in path[1:-1]:
        if not world.in_bounds(x, y) or not world.tile_walkable(x, y):
            return False
        if any(not entity.has(Item) for entity in world.entities_at(x, y)):
            return False

    return True


def find_ranged_target(world, caster, option: RangedOption):
    caster_name = caster
    candidates = []

    for entity in world.entities:
        if entity is caster:
            continue
        if not world.in_bounds(entity.x, entity.y):
            continue

        distance = max(abs(entity.x - caster.x), abs(entity.y - caster.y))
        if distance > option.range:
            continue

        if not path_is_clear(world, caster, entity):
            continue

        candidates.append((distance, entity))

    if not candidates:
        return None, []

    _, target = min(candidates, key=lambda item: item[0])
    return target, trace_line((caster.x, caster.y), (target.x, target.y))
