from __future__ import annotations

from components.ammo import Ammo
from components.material import Material
from components.equippable import Equippable
from components.equipment import Equipment
from components.spellbook import SpellBook
from components.inventory import Inventory
from components.item import Item
from components.name import Name
from entities.entity import Entity
from world.world import World


from dataclasses import dataclass


@dataclass(frozen=True)
class FireableOption:
    kind: str
    name: str
    usable: bool
    spell_index: int | None = None
    item: Entity | None = None


def ground_items_at(world: World, x: int, y: int) -> list[Entity]:
    return [entity for entity in world.entities if entity.x == x and entity.y == y and entity.has(Item)]


def entity_label(entity: Entity) -> str:
    name = entity.get(Name)
    label = name.value if name else "item"

    ammo = entity.get(Ammo)
    if ammo is not None:
        label += f" x{ammo.quantity}"

    material = entity.get(Material)
    if material is not None:
        label += f" x{material.quantity}"

    return label


def all_ammo_items_for_player(world: World, player: Entity) -> list[Entity]:
    items = [item for item in inventory_items(player) if _ammo_entity_available(item)]
    items.extend(item for item in ground_items_at(world, player.x, player.y) if _ammo_entity_available(item))
    equipment = player.get(Equipment)
    if equipment is not None:
        for slot in ("mainhand", "offhand"):
            item = equipment.slots.get(slot)
            if item is not None and _ammo_entity_available(item):
                items.append(item)
    return items


def inventory_items(entity: Entity) -> list[Entity]:
    inventory = entity.get(Inventory)
    return list(inventory.items) if inventory else []


def equippable_items_for_player(world: World, player: Entity) -> list[Entity]:
    items = [item for item in inventory_items(player) if item.has(Equippable)]
    items.extend(item for item in ground_items_at(world, player.x, player.y) if item.has(Equippable))
    return items


def ammo_items_for_player(world: World, player: Entity) -> list[Entity]:
    return usable_ammo_items_for_player(world, player)


def usable_ammo_items_for_player(world: World, player: Entity) -> list[Entity]:
    equipment = player.get(Equipment)
    if equipment is None:
        return []

    return [item for item in all_ammo_items_for_player(world, player) if ammo_is_usable(player, item)]


def ammo_is_usable(player: Entity, ammo_item: Entity) -> bool:
    equipment = player.get(Equipment)
    if equipment is None:
        return False

    if not _ammo_entity_available(ammo_item):
        return False

    ammo = ammo_item.get(Ammo)
    if ammo is not None and ammo.cast_style == "thrown":
        return True

    if _equipped_ammo_item(equipment, ammo_item):
        return True

    if ammo is None:
        return False

    weapon_kinds = _equipped_weapon_ammo_kinds(equipment)
    return any(_ammo_matches(ammo.kind, kind) for kind in weapon_kinds)


def equipped_ranged_weapon(player: Entity) -> Entity | None:
    equipment = player.get(Equipment)
    if equipment is None:
        return None

    for slot in ("mainhand", "offhand"):
        item = equipment.slots.get(slot)
        if item is None:
            continue
        if item.has(Ammo):
            return item

        weapon_equippable = item.get(Equippable)
        if weapon_equippable is not None and weapon_equippable.ammo_kind is not None:
            return item

    return None


def equipped_thrown_item(player: Entity) -> Entity | None:
    equipment = player.get(Equipment)
    if equipment is None:
        return None

    for slot in ("mainhand", "offhand"):
        item = equipment.slots.get(slot)
        if item is not None and _ammo_entity_available(item):
            return item

    return None


def fireable_options_for_player(world: World, player: Entity) -> list[FireableOption]:
    options: list[FireableOption] = []

    spellbook = player.get(SpellBook)
    if spellbook is not None:
        for index, spell in enumerate(spellbook.spells):
            options.append(FireableOption(kind="spell", name=spell.name, usable=True, spell_index=index))

    for item in all_ammo_items_for_player(world, player):
        ammo = item.get(Ammo)
        if ammo is None:
            continue

        kind = "thrown" if ammo.cast_style == "thrown" else "ammo"
        options.append(FireableOption(kind=kind, name=entity_label(item), usable=ammo_is_usable(player, item), item=item))

    return options


def _equipped_weapon_ammo_kinds(equipment: Equipment) -> list[str | tuple[str, ...] | list[str]]:
    kinds: list[str | tuple[str, ...] | list[str]] = []
    for slot in ("mainhand", "offhand"):
        item = equipment.slots.get(slot)
        if item is None:
            continue
        equippable = item.get(Equippable)
        if equippable is None or equippable.ammo_kind is None:
            continue
        kinds.append(equippable.ammo_kind)
    return kinds


def _equipped_ammo_item(equipment: Equipment, item: Entity) -> bool:
    for slot in ("mainhand", "offhand"):
        if equipment.slots.get(slot) is item and _ammo_entity_available(item):
            return True
    return False


def _ammo_entity_available(entity: Entity) -> bool:
    ammo = entity.get(Ammo)
    return ammo is not None and ammo.quantity > 0


def _ammo_matches(ammo_kind: str, weapon_kind: str | tuple[str, ...] | list[str]) -> bool:
    if isinstance(weapon_kind, str):
        return ammo_kind == weapon_kind

    return ammo_kind in weapon_kind
