from __future__ import annotations

from actions.action import Action
from actions.result import ActionResult
from components.inventory import Inventory
from components.ammo import Ammo
from components.material import Material
from components.name import Name
from entities.entity import Entity
from world.crafting import CraftIngredient, CraftRecipe
from world.world import World


class CraftItem(Action):
    def __init__(self, crafter: Entity, recipe: CraftRecipe):
        self.crafter = crafter
        self.recipe = recipe

    def perform(self, world: World) -> ActionResult:
        if self.crafter not in world.entities:
            return ActionResult()

        inventory = self.crafter.get(Inventory)
        if inventory is None:
            return ActionResult(delay_ms=0, message="You cannot craft right now.")

        for ingredient in self.recipe.inputs:
            if _available_amount(inventory.items, ingredient) < ingredient.amount:
                return ActionResult(delay_ms=0, message="Not enough materials.")

        for ingredient in self.recipe.inputs:
            _consume_amount(inventory.items, ingredient)

        output = self.recipe.build_output()
        inventory.items.append(output)
        output_name = output.get(Name).value if output.get(Name) else self.recipe.name
        output_quantity = _output_quantity(output)
        if output_quantity > 1:
            return ActionResult(delay_ms=0, message=f"Crafted {output_quantity} {output_name.lower()}.")
        return ActionResult(delay_ms=0, message=f"Crafted {output_name}.")


def _available_amount(items: list[Entity], ingredient: CraftIngredient) -> int:
    total = 0
    for item in items:
        if ingredient.source == "material":
            material = item.get(Material)
            if material is not None and material.kind == ingredient.kind:
                total += material.quantity
        elif ingredient.source == "ammo":
            ammo = item.get(Ammo)
            if ammo is not None and ammo.kind == ingredient.kind:
                total += ammo.quantity
    return total


def _consume_amount(items: list[Entity], ingredient: CraftIngredient) -> None:
    remaining = ingredient.amount
    for item in list(items):
        if ingredient.source == "material":
            material = item.get(Material)
            if material is None or material.kind != ingredient.kind:
                continue
            if material.quantity <= remaining:
                remaining -= material.quantity
                items.remove(item)
            else:
                material.quantity -= remaining
                remaining = 0
        elif ingredient.source == "ammo":
            ammo = item.get(Ammo)
            if ammo is None or ammo.kind != ingredient.kind:
                continue
            if ammo.quantity <= remaining:
                remaining -= ammo.quantity
                items.remove(item)
            else:
                ammo.quantity -= remaining
                remaining = 0
        if remaining <= 0:
            break


def _output_quantity(output: Entity) -> int:
    ammo = output.get(Ammo)
    if ammo is not None:
        return ammo.quantity

    material = output.get(Material)
    if material is not None:
        return material.quantity

    return 1