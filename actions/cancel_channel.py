from actions.action import Action
from actions.result import ActionResult
from components.channeling import Channeling
from entities.entity import Entity
from world.world import World


class CancelChannel(Action):
    def __init__(self, e: Entity, reason: str = "Your channel is interrupted."):
        self.e = e
        self.reason = reason

    def perform(self, world: World) -> ActionResult:
        if self.e not in world.entities:
            return ActionResult()

        channeling = self.e.get(Channeling)
        if channeling is None:
            return ActionResult()

        self.e._components.remove(channeling)
        return ActionResult(delay_ms=0, message=self.reason)
