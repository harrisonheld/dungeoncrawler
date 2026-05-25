from actions.action import Action
from actions.result import ActionResult
from components.ammo import Ammo
from components.inventory import Inventory
from components.material import Material
from components.name import Name
from components.item import Item
from entities.entity import Entity
from world.world import World


class PickupItem(Action):
    def __init__(self, e: Entity, item: Entity):
        self.e = e
        self.item = item

    def perform(self, world: World) -> ActionResult:
        if self.e not in world.entities or self.item not in world.entities or not self.item.has(Item):
            return ActionResult()

        inventory = self.e.get(Inventory)
        if inventory is None:
            return ActionResult(delay_ms=0, message="You cannot carry anything.")

        item_name = self.item.get(Name).value if self.item.get(Name) else "item"
        ammo = self.item.get(Ammo)
        if ammo is not None:
            for inventory_item in inventory.items:
                existing_ammo = inventory_item.get(Ammo)
                if existing_ammo is not None and existing_ammo.kind == ammo.kind:
                    existing_ammo.quantity += ammo.quantity
                    world.remove(self.item)
                    return ActionResult(delay_ms=0, message=f"Picked up {item_name} x{ammo.quantity}.")

        material = self.item.get(Material)
        if material is not None:
            for inventory_item in inventory.items:
                existing_material = inventory_item.get(Material)
                if existing_material is not None and existing_material.kind == material.kind:
                    existing_material.quantity += material.quantity
                    world.remove(self.item)
                    return ActionResult(delay_ms=0, message=f"Picked up {item_name} x{material.quantity}.")

        world.remove(self.item)
        inventory.items.append(self.item)
        return ActionResult(delay_ms=0, message=f"Picked up {item_name}{f' x{ammo.quantity}' if ammo else ''}.")
