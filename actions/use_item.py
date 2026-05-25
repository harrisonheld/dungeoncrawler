from __future__ import annotations

from actions.action import Action
from actions.result import ActionResult
from components.inventory import Inventory
from components.name import Name
from components.spellbook import SpellBook
from components.spellpage import SpellPage
from entities.entity import Entity
from world.world import World


class UseItem(Action):
    def __init__(self, user: Entity, item: Entity):
        self.user = user
        self.item = item

    def perform(self, world: World) -> ActionResult:
        if self.user not in world.entities:
            return ActionResult()

        inventory = self.user.get(Inventory)
        if inventory is None or self.item not in inventory.items:
            return ActionResult(delay_ms=0, message="You cannot use that.")

        page = self.item.get(SpellPage)
        if page is None:
            return ActionResult(delay_ms=0, message="Nothing happens.")

        spellbook = self.user.get(SpellBook)
        if spellbook is None:
            spellbook = SpellBook([page.spell])
            self.user.add(spellbook)
        elif all(existing.name != page.spell.name for existing in spellbook.spells):
            spellbook.spells.append(page.spell)
        else:
            return ActionResult(delay_ms=0, message=f"You already know {page.spell.name}.")

        inventory.items.remove(self.item)
        item_name = self.item.get(Name).value if self.item.get(Name) else "item"
        return ActionResult(delay_ms=0, message=f"Learned {page.spell.name} from {item_name}.")
