from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from components.ammo import Ammo
from components.appearance import Appearance
from components.equippable import Equippable
from components.item import Item
from components.material import Material
from components.name import Name
from entities.entity import Entity


@dataclass(frozen=True)
class CraftIngredient:
    source: str
    kind: str
    amount: int


@dataclass(frozen=True)
class CraftRecipe:
    name: str
    description: str
    inputs: tuple[CraftIngredient, ...]
    build_output: Callable[[], Entity]


def build_copper_nugget(quantity: int = 1) -> Entity:
    item = Entity(0, 0)
    item.add(Name("Copper Nugget"))
    item.add(Appearance("*", (190, 128, 72)))
    item.add(Item())
    item.add(Material("copper", quantity))
    return item


def build_copper_arrows(quantity: int = 8) -> Entity:
    item = Entity(0, 0)
    item.add(Name("Copper Arrows"))
    item.add(Appearance("/", (212, 180, 96)))
    item.add(Item())
    item.add(Ammo("arrow", quantity, damage=4, range=8, glyph="/", color=(212, 180, 96), cast_style="ammo"))
    return item


def build_copper_kunai(quantity: int = 8) -> Entity:
    item = Entity(0, 0)
    item.add(Name("Copper Kunai"))
    item.add(Appearance("!", (184, 145, 96)))
    item.add(Item())
    item.add(Ammo("kunai", quantity, damage=3, range=6, glyph="!", color=(184, 145, 96), cast_style="thrown"))
    return item


def build_thorned_copper_kunai(quantity: int = 8) -> Entity:
    item = Entity(0, 0)
    item.add(Name("Thorned Copper Kunai"))
    item.add(Appearance("!", (184, 145, 96)))
    item.add(Item())
    item.add(Ammo("kunai", quantity, damage=3, range=6, glyph="!", color=(184, 145, 96), cast_style="thrown", bleed_turns=2, bleed_stacks=2, bleed_damage_per_stack=1))
    return item


def build_copper_knife() -> Entity:
    item = Entity(0, 0)
    item.add(Name("Copper Knife"))
    item.add(Appearance("/", (184, 145, 96)))
    item.add(Item())
    item.add(Equippable("mainhand", melee_damage_bonus=2, bleed_turns=3, bleed_stacks=1, bleed_damage_per_stack=1))
    return item


def build_thorn_plant(quantity: int = 1) -> Entity:
    item = Entity(0, 0)
    item.add(Name("Thorn"))
    item.add(Appearance("^", (96, 160, 72)))
    item.add(Item())
    item.add(Material("thorn", quantity))
    return item


def build_fragmentation_grenade(quantity: int = 4) -> Entity:
    item = Entity(0, 0)
    item.add(Name("Fragmentation Grenade"))
    item.add(Appearance("*", (220, 160, 90)))
    item.add(Item())
    item.add(Ammo("grenade", quantity, damage=5, range=5, glyph="*", color=(220, 160, 90), radius=2, cast_style="thrown"))
    return item


CRAFTING_RECIPES: list[CraftRecipe] = [
    CraftRecipe(
        name="Copper Arrows x8",
        description="Consumes 1 copper nugget. Produces 8 copper arrows.",
        inputs=(CraftIngredient("material", "copper", 1),),
        build_output=lambda: build_copper_arrows(8),
    ),
    CraftRecipe(
        name="Copper Kunai x8",
        description="Consumes 1 copper nugget. Produces 8 copper kunai.",
        inputs=(CraftIngredient("material", "copper", 1),),
        build_output=lambda: build_copper_kunai(8),
    ),
    CraftRecipe(
        name="Thorned Copper Kunai x8",
        description="Consumes 8 copper kunai and 1 thorn. Produces 8 thorned copper kunai.",
        inputs=(CraftIngredient("ammo", "kunai", 8), CraftIngredient("material", "thorn", 1)),
        build_output=lambda: build_thorned_copper_kunai(8),
    ),
    CraftRecipe(
        name="Fragmentation Grenade x4",
        description="Consumes 1 grenade and 1 thorn. Produces 4 fragmentation grenades.",
        inputs=(CraftIngredient("ammo", "grenade", 1), CraftIngredient("material", "thorn", 1)),
        build_output=lambda: build_fragmentation_grenade(4),
    ),
]