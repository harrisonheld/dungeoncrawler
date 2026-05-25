from __future__ import annotations

from dataclasses import dataclass, field
import random
from typing import TYPE_CHECKING, Callable

from entities.entity import Entity

if TYPE_CHECKING:
    from actions.action import Action
    from world.world import World


@dataclass
class GameSession:
    world: World | None
    rng: random.Random
    target_provider: Callable[[], list[Entity]]
    message: str = ""
    state: str = ""
    should_quit: bool = False
    needs_enemy_turn: bool = False
    target_index: int = 0
    menu_index: int = 0
    menu_category_index: int = 0
    menu_option_index: int = 0
    look_x: int = 0
    look_y: int = 0
    pickup_items: list[Entity] = field(default_factory=list)
    pickup_index: int = 0
    inventory_items: list[Entity] = field(default_factory=list)
    inventory_index: int = 0
    equipment_slot_index: int = 0
    equipment_item_index: int = 0
    equipment_focus_slots: bool = True
    target_x: int = 0
    target_y: int = 0
    target_free_mode: bool = False
    message_log: list[str] = field(default_factory=list)

    def queue_action(self, action: Action, uses_turn: bool = False) -> None:
        assert self.world is not None and self.world.action_queue is not None
        self.world.action_queue.push(action)
        if uses_turn:
            self.needs_enemy_turn = True

    def targets(self) -> list[Entity]:
        return self.target_provider()
