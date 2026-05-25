from actions.action import Action
from actions.result import ActionResult
from components.inventory import Inventory
from entities.entity import Entity

class Die(Action):
    def __init__(self, e: Entity):
        self.e = e

    def perform(self, world) -> ActionResult:
        if self.e not in world.entities:
            return ActionResult()

        inv = self.e.get(Inventory)

        if inv:
            for i in inv.items:
                i.x = self.e.x
                i.y = self.e.y
                world.add(i)

        world.remove(self.e)
        return ActionResult(delay_ms=70, message="A foe falls.")
