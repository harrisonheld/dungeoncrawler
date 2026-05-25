from actions.action import Action
from actions.cancel_channel import CancelChannel
from actions.result import ActionResult, AnimationEvent
from actions.die import Die
from entities.entity import Entity
from components.health import Health
from components.stats import Stats
from components.name import Name
from components.channeling import Channeling
import random

HIT_COLOR = (220, 64, 64)
DODGE_COLOR = (90, 160, 255)

class Attack(Action):
    def __init__(self, a: Entity, t: Entity):
        self.a = a
        self.t = t

    def perform(self, world) -> ActionResult:
        if self.a not in world.entities or self.t not in world.entities:
            return ActionResult()

        hp = self.t.get(Health)
        st = self.a.get(Stats)
        target_stats = self.t.get(Stats)

        if not hp:
            return ActionResult(delay_ms=90)

        dmg = st.strength if st else 1
        dodge_chance = 0.10 + (target_stats.evasion if target_stats else 0) * 0.08

        if random.random() < min(0.55, dodge_chance):
            target_name = self.t.get(Name).value if self.t.get(Name) else "target"
            return ActionResult(
                delay_ms=120,
                message=f"{target_name} dodges.",
                animations=[AnimationEvent(self.t.x, self.t.y, "~", DODGE_COLOR, 220)],
            )

        hp.hp = max(0, hp.hp - dmg)
        target_name = self.t.get(Name).value if self.t.get(Name) else "target"
        attacker_name = self.a.get(Name).value if self.a.get(Name) else "attacker"

        result = ActionResult(
            delay_ms=140,
            message=f"{attacker_name} hits {target_name} for {dmg}.",
            animations=[AnimationEvent(self.t.x, self.t.y, "+", HIT_COLOR, 220)],
        )

        if self.t.get(Channeling) is not None:
            result.follow_up_actions.append(CancelChannel(self.t, "Your channel is interrupted."))

        if hp.hp <= 0:
            result.follow_up_actions.append(Die(self.t))

        return result
