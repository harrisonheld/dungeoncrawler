from actions.action import Action
from actions.cancel_channel import CancelChannel
from actions.die import Die
from actions.result import ActionResult, AnimationEvent
from components.bleeding import Bleeding
from components.burning import Burning
from components.channeling import Channeling
from components.health import Health
from entities.entity import Entity
from world.world import World


BURN_COLOR = (255, 120, 60)
BLEED_COLOR = (170, 40, 40)


class ApplyStatusEffects(Action):
    def perform(self, world: World) -> ActionResult:
        result = ActionResult(delay_ms=0)

        for entity in list(world.entities):
            bleeding = entity.get(Bleeding)
            if bleeding is not None:
                hp = entity.get(Health)
                if hp is not None:
                    hp.hp = max(0, hp.hp - bleeding.damage_per_turn)
                    for _ in range(max(1, bleeding.stacks)):
                        result.animations.append(AnimationEvent(entity.x, entity.y, "'", BLEED_COLOR, 180))
                    if hp.hp <= 0:
                        result.follow_up_actions.append(Die(entity))

                bleeding.turns_remaining -= 1
                if bleeding.turns_remaining <= 0 and bleeding in entity._components:
                    entity._components.remove(bleeding)

            burning = entity.get(Burning)
            if burning is not None:
                hp = entity.get(Health)
                if hp is not None:
                    hp.hp = max(0, hp.hp - burning.damage_per_turn)
                    result.animations.append(AnimationEvent(entity.x, entity.y, "~", BURN_COLOR, 180))
                    if hp.hp <= 0:
                        result.follow_up_actions.append(Die(entity))

                    if entity.get(Channeling) is not None:
                        result.follow_up_actions.append(CancelChannel(entity, "Your channel is broken by the flames."))

                burning.turns_remaining -= 1
                if burning.turns_remaining <= 0 and burning in entity._components:
                    entity._components.remove(burning)

        return result
