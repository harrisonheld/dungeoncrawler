from actions.action import Action
from actions.result import ActionResult
from components.equipment import Equipment
from components.equippable import Equippable
from components.inventory import Inventory
from components.item import Item
from components.name import Name
from entities.entity import Entity
from world.world import World


class EquipItem(Action):
    def __init__(self, e: Entity, item: Entity, slot: str | None = None):
        self.e = e
        self.item = item
        self.slot = slot

    def perform(self, world: World) -> ActionResult:
        if self.e not in world.entities or not self.item.has(Item):
            return ActionResult()

        inventory = self.e.get(Inventory)
        equipment = self.e.get(Equipment)
        equippable = self.item.get(Equippable)
        if inventory is None or equipment is None or equippable is None:
            return ActionResult(delay_ms=0, message="That cannot be equipped.")

        slot = self.slot or equippable.slot
        allowed_slots = equippable.allowed_slots or (equippable.slot,)
        if slot not in allowed_slots:
            return ActionResult(delay_ms=0, message="That item does not fit that slot.")

        if self.item in world.entities:
            world.remove(self.item)
        elif self.item in inventory.items:
            inventory.items.remove(self.item)

        old_item = equipment.slots.get(slot)
        if old_item is not None and old_item is not self.item:
            inventory.items.append(old_item)

        equipment.slots[slot] = self.item
        item_name = self.item.get(Name).value if self.item.get(Name) else "item"
        return ActionResult(delay_ms=0, message=f"Equipped {item_name} to {slot}.")
