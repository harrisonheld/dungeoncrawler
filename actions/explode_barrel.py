from __future__ import annotations

from actions.action import Action
from actions.die import Die
from actions.result import ActionResult, AnimationEvent
from components.explosive_barrel import ExplosiveBarrel
from components.health import Health
from components.name import Name
from entities.entity import Entity
from actions.ranged import radius_animation_events
from world.world import World


class ExplodeBarrel(Action):
    def __init__(self, barrel: Entity):
        self.barrel = barrel

    def perform(self, world: World) -> ActionResult:
        if self.barrel not in world.entities:
            return ActionResult()

        barrel = self.barrel.get(ExplosiveBarrel)
        if barrel is None:
            return ActionResult()

        center_x = self.barrel.x
        center_y = self.barrel.y
        barrel_name = self.barrel.get(Name).value if self.barrel.get(Name) else "barrel"
        result = ActionResult(
            delay_ms=120,
            message=f"{barrel_name} explodes!",
        )

        result.animations.extend(
            radius_animation_events(
                center_x,
                center_y,
                barrel.explosion_radius,
                world,
                center_glyph="*",
                ring_glyph="~",
                center_color=(255, 210, 140),
                ring_color=(255, 170, 80),
                duration_ms=240,
            )
        )

        for entity in list(world.entities):
            if max(abs(entity.x - center_x), abs(entity.y - center_y)) > barrel.explosion_radius:
                continue

            health = entity.get(Health)
            if health is not None:
                health.hp = max(0, health.hp - barrel.explosion_damage)
                result.animations.append(AnimationEvent(entity.x, entity.y, "+", (255, 120, 60), 220))
                if health.hp <= 0:
                    result.follow_up_actions.append(Die(entity))

            if entity is not self.barrel and entity.get(ExplosiveBarrel) is not None:
                result.follow_up_actions.append(ExplodeBarrel(entity))

        world.remove(self.barrel)
        return result