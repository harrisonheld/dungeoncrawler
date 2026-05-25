from actions.action import Action
from actions.cancel_channel import CancelChannel
from actions.advance_channel import AdvanceChannel
from actions.result import ActionResult
from actions.attack import Attack
from components.channeling import Channeling
from components.health import Health
from entities.entity import Entity
from world.world import World

class Move(Action):
    def __init__(self, e: Entity, dx: int, dy: int):
        self.e = e
        self.dx = dx
        self.dy = dy

    def perform(self, world: World) -> ActionResult:
        if self.e not in world.entities:
            return ActionResult()

        nx = self.e.x + self.dx
        ny = self.e.y + self.dy

        channeling = self.e.get(Channeling)
        if channeling is not None and self.dx == 0 and self.dy == 0:
            return ActionResult(delay_ms=85, follow_up_actions=[AdvanceChannel(self.e)])

        if not world.in_bounds(nx, ny) or not world.tile_walkable(nx, ny):
            return ActionResult(delay_ms=85, message="The way is blocked.")

        blocker = world.blocking_entity_at(nx, ny)
        if blocker is not None and blocker is not self.e:
            if blocker.get(Health):
                return ActionResult(
                    delay_ms=120,
                    message="You lunge into combat.",
                    follow_up_actions=[Attack(self.e, blocker)],
                )

            return ActionResult(delay_ms=85, message="The way is blocked.")

        self.e.x = nx
        self.e.y = ny

        if channeling is not None:
            return ActionResult(delay_ms=85, message="Your channel is interrupted.", follow_up_actions=[CancelChannel(self.e)])

        return ActionResult(delay_ms=85)
