from abc import ABC, abstractmethod
from world.world import World
from actions.result import ActionResult

class Action(ABC):
    @abstractmethod
    def perform(self, world: World) -> ActionResult:
        raise NotImplementedError
