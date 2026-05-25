from actions.action import Action
from actions.result import ActionResult
from components.equipment import Equipment
from components.spellbook import SpellBook
from entities.entity import Entity
from world.items import fireable_options_for_player
from world.world import World


class SelectRanged(Action):
    def __init__(self, e: Entity, step: int = 1):
        self.e = e
        self.step = step

    def perform(self, world: World) -> ActionResult:
        if self.e not in world.entities:
            return ActionResult()

        equipment = self.e.get(Equipment)
        if equipment is None:
            return ActionResult(delay_ms=0, message="No ranged option available.")

        options = fireable_options_for_player(world, self.e)
        if not options:
            return ActionResult(delay_ms=0, message="No ranged option available.")

        equipment.ranged_selection_index = (equipment.ranged_selection_index + self.step) % len(options)
        option = options[equipment.ranged_selection_index]
        if option.kind == "spell":
            spellbook = self.e.get(SpellBook)
            if spellbook is not None and option.spell_index is not None:
                spellbook.selected_index = option.spell_index
            equipment.ranged_mode = "spell"
        elif option.kind == "ammo":
            equipment.ranged_mode = "ammo"
        elif option.kind == "thrown":
            equipment.ranged_mode = "weapon"

        label = f"Selected {option.name}."
        return ActionResult(delay_ms=0, message=label)
