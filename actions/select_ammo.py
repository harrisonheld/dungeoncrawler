from actions.action import Action
from actions.result import ActionResult
from components.ammo import Ammo
from components.equipment import Equipment
from components.name import Name
from entities.entity import Entity
from ui.selection import cycle_index
from world.items import all_ammo_items_for_player, ammo_is_usable
from world.world import World


class SelectAmmo(Action):
    def __init__(self, e: Entity, step: int = 1):
        self.e = e
        self.step = step

    def perform(self, world: World) -> ActionResult:
        if self.e not in world.entities:
            return ActionResult()

        equipment = self.e.get(Equipment)
        if equipment is None:
            return ActionResult(delay_ms=0, message="No ammo available.")

        candidates = [item for item in all_ammo_items_for_player(world, self.e) if ammo_is_usable(self.e, item)]
        if not candidates:
            return ActionResult(delay_ms=0, message="No ammo available.")

        all_ammo = all_ammo_items_for_player(world, self.e)
        current_index = equipment.selected_ammo_index % len(all_ammo) if all_ammo else 0
        usable_indices = [index for index, item in enumerate(all_ammo) if ammo_is_usable(self.e, item)]
        current_position = usable_indices.index(current_index) if current_index in usable_indices else 0
        next_position = cycle_index(current_position, self.step, len(usable_indices))
        equipment.selected_ammo_index = usable_indices[next_position]
        selected = all_ammo[equipment.selected_ammo_index]
        ammo = selected.get(Ammo)
        equipment.ranged_mode = "weapon" if ammo is not None and ammo.cast_style == "thrown" else "ammo"
        selected_name_component = selected.get(Name)
        selected_name = selected_name_component.value if selected_name_component is not None else "ammo"
        return ActionResult(delay_ms=0, message=f"Selected {selected_name}.")
