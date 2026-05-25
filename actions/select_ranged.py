from actions.action import Action
from actions.result import ActionResult
from components.equipment import Equipment
from components.spellbook import SpellBook
from entities.entity import Entity
from ui.selection import cycle_index
from world.world import World


class SelectRanged(Action):
    def __init__(self, e: Entity, step: int = 1):
        self.e = e
        self.step = step

    def perform(self, world: World) -> ActionResult:
        if self.e not in world.entities:
            return ActionResult()

        spellbook = self.e.get(SpellBook)
        if spellbook is None or not spellbook.spells:
            return ActionResult(delay_ms=0, message="No ranged option available.")

        spellbook.selected_index = cycle_index(spellbook.selected_index, self.step, len(spellbook.spells))
        equipment = self.e.get(Equipment)
        if equipment is not None:
            equipment.ranged_mode = "spell"
        selected = spellbook.current()
        label = f"Selected {selected.name}." if selected else "No ranged option available."
        return ActionResult(delay_ms=0, message=label)
