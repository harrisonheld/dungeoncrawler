from __future__ import annotations

from actions.action import Action
from actions.result import ActionResult
from components.equipment import Equipment
from components.spellbook import SpellBook
from entities.entity import Entity
from ui.selection import cycle_index
from world.items import all_ammo_items_for_player, ammo_is_usable, fireable_options_for_player
from world.world import World


class SelectFireable(Action):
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

        equipment.ranged_selection_index = cycle_index(equipment.ranged_selection_index, self.step, len(options))
        option = options[equipment.ranged_selection_index]

        spellbook = self.e.get(SpellBook)
        if option.kind == "spell" and option.spell_index is not None and spellbook is not None:
            spellbook.selected_index = option.spell_index
            equipment.ranged_mode = "spell"
        elif option.kind == "ammo" and option.item is not None:
            all_ammo = all_ammo_items_for_player(world, self.e)
            if option.item in all_ammo:
                equipment.selected_ammo_index = all_ammo.index(option.item)
            equipment.ranged_mode = "ammo"
        elif option.kind == "thrown" and option.item is not None:
            all_ammo = all_ammo_items_for_player(world, self.e)
            if option.item in all_ammo:
                equipment.selected_ammo_index = all_ammo.index(option.item)
            equipment.ranged_mode = "weapon"

        return ActionResult(delay_ms=0, message=f"Selected {option.name}.")
