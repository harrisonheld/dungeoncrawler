from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Callable

from entities.entity import Entity

if TYPE_CHECKING:
    from actions.action import Action
    from world.world import World


@dataclass
class GameSession:
    world: World
    target_provider: Callable[[], list[Entity]]
    message: str = ""
    state: str = ""
    needs_enemy_turn: bool = False
    target_index: int = 0
    pickup_items: list[Entity] = field(default_factory=list)
    pickup_index: int = 0
    equipment_slot_index: int = 0
    equipment_item_index: int = 0
    equipment_focus_slots: bool = True

    def queue_action(self, action: Action, uses_turn: bool = False) -> None:
        assert self.world.action_queue is not None
        self.world.action_queue.push(action)
        if uses_turn:
            self.needs_enemy_turn = True

    def targets(self) -> list[Entity]:
        return self.target_provider()
