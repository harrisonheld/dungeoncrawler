from __future__ import annotations

from dataclasses import dataclass
import random
from typing import Callable

from actions.ranged import flame_wheel, magic_bolt, sunder_mind
from components.ammo import Ammo
from components.appearance import Appearance
from components.blocking import Blocking
from components.equipment import Equipment
from components.equippable import Equippable
from components.explosive_barrel import ExplosiveBarrel
from components.health import Health
from components.hostile import Hostile
from components.inventory import Inventory
from components.item import Item
from components.name import Name
from components.player import Player
from components.spellbook import SpellBook
from components.spellpage import SpellPage
from components.stats import Stats
from entities.entity import Entity
from engine.action_queue import ActionQueue
from world.crafting import build_copper_knife, build_copper_kunai, build_copper_nugget, build_copper_arrows, build_thorn_plant
from world.generation import generate_dungeon
from world.world import World


@dataclass(frozen=True)
class CharacterPreset:
    name: str
    category: str
    description: str
    builder: Callable[[], Entity]


def _add_item(player: Entity, item: Entity) -> None:
    inventory = player.get(Inventory)
    if inventory is not None:
        inventory.items.append(item)


def _equip_item(player: Entity, slot: str, item: Entity) -> None:
    equipment = player.get(Equipment)
    if equipment is not None:
        inventory = player.get(Inventory)
        if inventory is not None and item in inventory.items:
            inventory.items.remove(item)
        equipment.slots[slot] = item


def _make_base_player(name: str, hp: int, strength: int, evasion: int) -> Entity:
    player = Entity(0, 0)
    player.add(Player())
    player.add(Blocking())
    player.add(Name(name))
    player.add(Appearance("@", (245, 245, 245)))
    player.add(Health(hp, hp))
    player.add(Stats(strength, evasion))
    player.add(Inventory())
    player.add(Equipment())
    return player


def _build_spell_page_item(spell) -> Entity:
    item = Entity(0, 0)
    item.add(Name("Spell Page"))
    item.add(Appearance("?", (120, 190, 255)))
    item.add(Item())
    item.add(SpellPage(spell))
    return item


def _build_barrel() -> Entity:
    barrel = Entity(0, 0)
    barrel.add(Name("Explosive Barrel"))
    barrel.add(Appearance("B", (210, 120, 60)))
    barrel.add(Blocking())
    barrel.add(Health(4, 4))
    barrel.add(ExplosiveBarrel())
    return barrel


def _build_equippable_item(name: str, glyph: str, color: tuple[int, int, int], slot: str, melee_damage_bonus: int = 0, armor_bonus: int = 0, ammo_kind: str | tuple[str, ...] | list[str] | None = None) -> Entity:
    item = Entity(0, 0)
    item.add(Name(name))
    item.add(Appearance(glyph, color))
    item.add(Item())
    item.add(Equippable(slot, melee_damage_bonus=melee_damage_bonus, armor_bonus=armor_bonus, ammo_kind=ammo_kind))
    return item


def _build_ammo_item(name: str, glyph: str, color: tuple[int, int, int], kind: str, quantity: int, damage: int, range_: int, radius: int = 0) -> Entity:
    item = Entity(0, 0)
    item.add(Name(name))
    item.add(Appearance(glyph, color))
    item.add(Item())
    item.add(Ammo(kind, quantity, damage=damage, range=range_, glyph=glyph, color=color, radius=radius, cast_style="ammo"))
    return item


def _build_thrown_weapon(name: str, glyph: str, color: tuple[int, int, int], kind: str, quantity: int, damage: int, range_: int, radius: int = 0) -> Entity:
    item = Entity(0, 0)
    item.add(Name(name))
    item.add(Appearance(glyph, color))
    item.add(Item())
    item.add(Ammo(kind, quantity, damage=damage, range=range_, glyph=glyph, color=color, radius=radius, cast_style="thrown"))
    return item


def _make_swordsman() -> Entity:
    player = _make_base_player("swordsman", 34, 6, 2)
    sword = _build_equippable_item("Copper Short Sword", "/", (198, 132, 72), "mainhand", melee_damage_bonus=3)
    shield = _build_equippable_item("Copper Shield", "(", (198, 132, 72), "offhand", armor_bonus=1)
    cap = _build_equippable_item("Copper Cap", "^", (198, 132, 72), "head", armor_bonus=1)
    boots = _build_equippable_item("Copper Boots", "]", (198, 132, 72), "feet", armor_bonus=1)
    for item in (sword, shield, cap, boots):
        _add_item(player, item)
    _equip_item(player, "mainhand", sword)
    _equip_item(player, "offhand", shield)
    _equip_item(player, "head", cap)
    _equip_item(player, "feet", boots)
    return player


def _make_mage() -> Entity:
    player = _make_base_player("mage", 26, 3, 4)
    player.add(SpellBook([magic_bolt()]))
    robe = _build_equippable_item("Cloth Robe", "[", (170, 170, 210), "torso", armor_bonus=1)
    _add_item(player, robe)
    _equip_item(player, "torso", robe)
    return player


def _make_archer() -> Entity:
    player = _make_base_player("archer", 28, 4, 4)
    bow = _build_equippable_item("Copper Short Bow", "}", (198, 132, 72), "mainhand", melee_damage_bonus=1, ammo_kind="arrow")
    arrows = build_copper_arrows(12)
    _add_item(player, bow)
    _add_item(player, arrows)
    _equip_item(player, "mainhand", bow)
    return player


def _make_thrower() -> Entity:
    player = _make_base_player("thrower", 30, 4, 3)
    kunai = build_copper_kunai(8)
    grenade = _build_thrown_weapon("Grenade", "*", (220, 160, 90), "grenade", 4, damage=5, range_=5, radius=1)
    knife = build_copper_knife()
    _add_item(player, knife)
    _add_item(player, kunai)
    _add_item(player, grenade)
    return player


def _make_naked() -> Entity:
    return _make_base_player("Naked", 30, 4, 2)


def _make_harrison() -> Entity:
    player = _make_base_player("Harrison", 30, 5, 2)
    sword = _build_equippable_item("Short Sword", "/", (220, 220, 220), "mainhand", melee_damage_bonus=3)
    shield = _build_equippable_item("Wooden Shield", "(", (170, 150, 120), "offhand", armor_bonus=1)
    cap = _build_equippable_item("Leather Cap", "^", (190, 170, 120), "head", armor_bonus=1)
    boots = _build_equippable_item("Leather Boots", "]", (160, 120, 90), "feet", armor_bonus=1)
    armor = _build_equippable_item("Leather Armor", "[", (150, 120, 110), "torso", armor_bonus=2)
    bow = _build_equippable_item("Copper Short Bow", "}", (198, 132, 72), "mainhand", melee_damage_bonus=1, ammo_kind="arrow")
    arrows = build_copper_arrows(18)
    kunai = build_copper_kunai(8)
    grenade = _build_thrown_weapon("Grenade", "*", (220, 160, 90), "grenade", 6, damage=5, range_=5, radius=1)
    for item in (sword, shield, cap, boots, armor, bow, arrows, kunai, grenade):
        _add_item(player, item)
    _equip_item(player, "mainhand", bow)
    _equip_item(player, "offhand", shield)
    _equip_item(player, "head", cap)
    _equip_item(player, "feet", boots)
    _equip_item(player, "torso", armor)
    return player


CHARACTER_PRESETS: list[CharacterPreset] = [
    CharacterPreset("swordsman", "Melee", "Starts with a sword and shield.", _make_swordsman),
    CharacterPreset("mage", "Mage", "Starts with robes and a stronger mind.", _make_mage),
    CharacterPreset("archer", "Rogue", "Starts with a copper bow and 12 arrows.", _make_archer),
    CharacterPreset("thrower", "Rogue", "Starts with a copper knife, kunai, and grenades.", _make_thrower),
    CharacterPreset("naked", "Other", "Starts with nothing.", _make_naked),
    CharacterPreset("Harrison", "Other", "Starts with everything for testing.", _make_harrison),
]

CHARACTER_CATEGORIES = ("Melee", "Mage", "Rogue", "Other")


def presets_by_category() -> dict[str, list[CharacterPreset]]:
    grouped: dict[str, list[CharacterPreset]] = {category: [] for category in CHARACTER_CATEGORIES}
    for preset in CHARACTER_PRESETS:
        grouped[preset.category].append(preset)
    return grouped


def targetable_enemies(world: World) -> list[Entity]:
    player = world.player
    if player is None or player not in world.entities:
        return []

    enemies = []
    for entity in world.entities:
        if entity is player:
            continue
        if not entity.has(Hostile) and not entity.has(ExplosiveBarrel):
            continue
        enemies.append(entity)

    enemies.sort(key=lambda entity: (abs(entity.x - player.x) + abs(entity.y - player.y), entity.get(Name).value if entity.get(Name) else "something"))
    return enemies


def _spawn_enemy(x: int, y: int, rng: random.Random, index: int) -> Entity:
    templates: list[tuple[str, str, tuple[int, int, int], int, int, int]] = [
        ("Goblin", "g", (80, 200, 120), 10, 3, 1),
        ("Bat", "b", (190, 190, 255), 6, 2, 3),
        ("Orc", "o", (220, 150, 90), 14, 4, 0),
    ]
    name, glyph, color, hp, strength, evasion = templates[index % len(templates)]
    enemy = Entity(x, y)
    enemy.add(Name(name))
    enemy.add(Appearance(glyph, color))
    enemy.add(Blocking())
    enemy.add(Inventory())
    enemy.add(Health(hp, hp))
    enemy.add(Stats(strength, evasion))
    enemy.add(Hostile(chase_range=18 + rng.randint(0, 6)))

    inventory = enemy.get(Inventory)
    if inventory is not None:
        if name == "Goblin":
            inventory.items.append(build_copper_nugget(1))
        elif name == "Orc":
            inventory.items.append(build_copper_nugget(2))
    return enemy


def _initialize_ranged_mode(player: Entity) -> None:
    equipment = player.get(Equipment)
    if equipment is None:
        return

    if player.get(SpellBook) is not None:
        equipment.ranged_mode = "spell"
        return

    ammo_items: list[Entity] = []
    inventory = player.get(Inventory)
    if inventory is not None:
        ammo_items.extend(item for item in inventory.items if item.get(Ammo) is not None)

    for slot in ("mainhand", "offhand"):
        item = equipment.slots.get(slot)
        if item is not None and item.get(Ammo) is not None:
            ammo_items.append(item)

    if any(((ammo := item.get(Ammo)) is not None and ammo.cast_style == "thrown") for item in ammo_items):
        equipment.ranged_mode = "weapon"
    elif ammo_items:
        equipment.ranged_mode = "ammo"


def _spawn_items(world: World, rng: random.Random, player_start: tuple[int, int]) -> None:
    start_x, start_y = player_start
    extra_items = [
        _build_equippable_item("Leather Armor", "[", (150, 120, 110), "torso", armor_bonus=2),
        _build_equippable_item("Wooden Shield", "(", (170, 150, 120), "offhand", armor_bonus=1),
        build_copper_arrows(6),
        build_copper_kunai(6),
        _build_thrown_weapon("Grenade", "*", (220, 160, 90), "grenade", 6, damage=5, range_=5, radius=1),
        _build_spell_page_item(magic_bolt()),
        _build_spell_page_item(flame_wheel()),
        _build_spell_page_item(sunder_mind()),
    ]

    for item in extra_items:
        position = _random_open_tile(world, rng, forbidden={(start_x, start_y)})
        item.x, item.y = position
        world.add(item)


def _spawn_barrels(world: World, rng: random.Random, player_start: tuple[int, int]) -> None:
    start_x, start_y = player_start
    for _ in range(4):
        barrel = _build_barrel()
        barrel.x, barrel.y = _random_open_tile(world, rng, forbidden={(start_x, start_y)})
        world.add(barrel)


def _spawn_plants(world: World, rng: random.Random, player_start: tuple[int, int]) -> None:
    start_x, start_y = player_start
    for _ in range(5):
        thorn = build_thorn_plant()
        thorn.x, thorn.y = _random_open_tile(world, rng, forbidden={(start_x, start_y)})
        world.add(thorn)


def _random_open_tile(world: World, rng: random.Random, forbidden: set[tuple[int, int]]) -> tuple[int, int]:
    candidates = [
        (x, y)
        for y in range(world.height)
        for x in range(world.width)
        if world.tile_walkable(x, y)
        and (x, y) not in forbidden
        and not world.entities_at(x, y)
    ]
    if not candidates:
        return next(iter(forbidden)) if forbidden else (0, 0)
    return rng.choice(candidates)


def create_new_game(preset: CharacterPreset, rng: random.Random) -> World:
    world = World(40, 25)
    world.action_queue = ActionQueue()

    player_start, enemy_spawns = generate_dungeon(world, rng)
    player = preset.builder()
    player.x, player.y = player_start
    world.player = player
    world.add(player)
    _initialize_ranged_mode(player)

    for index, spawn in enumerate(enemy_spawns):
        world.add(_spawn_enemy(spawn[0], spawn[1], rng, index))

    _spawn_items(world, rng, player_start)
    _spawn_barrels(world, rng, player_start)
    _spawn_plants(world, rng, player_start)
    return world