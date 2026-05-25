from actions.action import Action
from actions.cancel_channel import CancelChannel
from actions.die import Die
from actions.ranged import ProjectilePath
from actions.result import ActionResult, AnimationEvent
from components.channeling import Channeling
from components.health import Health
from components.name import Name
from entities.entity import Entity
from world.world import World


CHANNEL_COLOR = (170, 90, 255)
HIT_COLOR = (220, 64, 64)


class AdvanceChannel(Action):
    def __init__(self, e: Entity):
        self.e = e

    def perform(self, world: World) -> ActionResult:
        if self.e not in world.entities:
            return ActionResult()

        channeling = self.e.get(Channeling)
        if channeling is None:
            return ActionResult()

        if self.e.x != channeling.origin_x or self.e.y != channeling.origin_y:
            return ActionResult(follow_up_actions=[CancelChannel(self.e)])

        if channeling.target not in world.entities:
            return ActionResult(follow_up_actions=[CancelChannel(self.e, "Your channel has no target.")])

        target = channeling.target
        distance = max(abs(target.x - self.e.x), abs(target.y - self.e.y))
        if distance > channeling.spell.range:
            return ActionResult(follow_up_actions=[CancelChannel(self.e, "Your channel slips out of range.")])

        channeling.turns_remaining -= 1
        if channeling.turns_remaining > 0:
            caster_name = self.e.get(Name).value if self.e.get(Name) else "caster"
            return ActionResult(message=f"{caster_name} channels {channeling.spell.name}... ({channeling.turns_remaining})")

        hp = target.get(Health)
        if hp is None:
            return ActionResult(follow_up_actions=[CancelChannel(self.e)])

        hp.hp = max(0, hp.hp - channeling.spell.damage)
        caster_name = self.e.get(Name).value if self.e.get(Name) else "caster"
        target_name = target.get(Name).value if target.get(Name) else "target"
        result = ActionResult(
            delay_ms=160,
            message=f"{caster_name} completes {channeling.spell.name} on {target_name} for {channeling.spell.damage}.",
            projectiles=[
                ProjectilePath(
                    path=[(self.e.x, self.e.y), (target.x, target.y)],
                    glyph=channeling.spell.glyph,
                    color=CHANNEL_COLOR,
                    duration_ms=300,
                )
            ],
            animations=[AnimationEvent(target.x, target.y, "+", HIT_COLOR, 220)],
            follow_up_actions=[CancelChannel(self.e, "")],
        )

        if hp.hp <= 0:
            result.follow_up_actions.append(Die(target))

        return result
