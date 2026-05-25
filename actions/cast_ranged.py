from actions.action import Action
from actions.apply_status_effects import ApplyStatusEffects
from actions.cancel_channel import CancelChannel
from actions.die import Die
from actions.ranged import ProjectilePath, trace_line
from actions.result import ActionResult, AnimationEvent
from components.ammo import Ammo
from components.burning import Burning
from components.channeling import Channeling
from components.equipment import Equipment
from components.health import Health
from components.inventory import Inventory
from components.name import Name
from components.spellbook import SpellBook
from entities.entity import Entity
from world.items import all_ammo_items_for_player, ammo_is_usable, equipped_thrown_item
from world.world import World


CAST_COLOR = (158, 90, 230)
HIT_COLOR = (220, 64, 64)


class CastRanged(Action):
    def __init__(self, e: Entity, target: Entity | None = None):
        self.e = e
        self.target = target

    def perform(self, world: World) -> ActionResult:
        if self.e not in world.entities:
            return ActionResult()

        equipment = self.e.get(Equipment)
        spellbook = self.e.get(SpellBook)
        if spellbook is None:
            return ActionResult(delay_ms=70, message="No ranged option equipped.")

        option = spellbook.current()
        if option is None:
            return ActionResult(delay_ms=70, message="No ranged option equipped.")

        if equipment is not None and equipment.ranged_mode in ("ammo", "weapon"):
            return self._cast_thrown_weapon(world, equipment)

        if option.cast_style == "self_aoe":
            return self._cast_flame_wheel(world, option)

        if option.cast_style == "channel_target":
            return self._start_channel(world, option)

        if self.target is None or self.target not in world.entities:
            return ActionResult()

        return self._cast_magic_bolt(world, option)

    def _cast_thrown_weapon(self, world: World, equipment: Equipment) -> ActionResult:
        ammo_items = all_ammo_items_for_player(world, self.e)
        if not ammo_items:
            return ActionResult(delay_ms=70, message="No throwable weapon available.")

        selected = ammo_items[equipment.selected_ammo_index % len(ammo_items)]
        ammo = selected.get(Ammo)
        if ammo is None or ammo.quantity <= 0 or not ammo_is_usable(self.e, selected):
            return ActionResult(delay_ms=70, message="No throwable weapon available.")

        if self.target is None or self.target not in world.entities:
            return ActionResult(delay_ms=70, message=f"No target for {selected.get(Name).value if selected.get(Name) else 'ammo'}.")

        distance = max(abs(self.target.x - self.e.x), abs(self.target.y - self.e.y))
        if distance > ammo.range:
            return ActionResult(delay_ms=70, message=f"{self.target.get(Name).value if self.target.get(Name) else 'target'} is out of range.")

        path = trace_line((self.e.x, self.e.y), (self.target.x, self.target.y))
        if len(path) < 2:
            return ActionResult(delay_ms=70, message="No target.")

        target_name = self.target.get(Name).value if self.target.get(Name) else "target"
        caster_name = self.e.get(Name).value if self.e.get(Name) else "caster"
        result = ActionResult(
            delay_ms=140,
            message=f"{caster_name} throws {selected.get(Name).value if selected.get(Name) else 'ammo'} at {target_name} for {ammo.damage}.",
            projectiles=[ProjectilePath(path=path, glyph=ammo.glyph, color=ammo.color, duration_ms=280)],
            animations=[],
        )

        hp = self.target.get(Health)
        if hp is not None:
            hp.hp = max(0, hp.hp - ammo.damage)
            if hp.hp <= 0:
                result.follow_up_actions.append(Die(self.target))

        result.animations.extend(self._build_explosion_animations(world, ammo))

        if ammo.radius > 0:
            for entity in list(world.entities):
                if entity in (self.e, self.target):
                    continue
                if max(abs(entity.x - self.target.x), abs(entity.y - self.target.y)) > ammo.radius:
                    continue
                other_hp = entity.get(Health)
                if other_hp is None:
                    continue
                other_hp.hp = max(0, other_hp.hp - ammo.damage)
                result.animations.append(AnimationEvent(entity.x, entity.y, "+", ammo.color, 220))
                if other_hp.hp <= 0:
                    result.follow_up_actions.append(Die(entity))

        ammo.quantity -= 1
        if ammo.quantity <= 0:
            inventory = self.e.get(Inventory)
            if inventory is not None and selected in inventory.items:
                inventory.items.remove(selected)
            elif equipped_thrown_item(self.e) is selected:
                for slot in ("mainhand", "offhand"):
                    if equipment.slots.get(slot) is selected:
                        equipment.slots[slot] = None
            elif selected in world.entities:
                world.remove(selected)

        return result

    def _build_explosion_animations(self, world: World, ammo: Ammo) -> list[AnimationEvent]:
        if self.target is None:
            return []

        center_x = self.target.x
        center_y = self.target.y
        flash_color = ammo.color
        ember_color = (255, 195, 110)

        animations = [AnimationEvent(center_x, center_y, "*", flash_color, 220)]
        for dx, dy, glyph, color in (
            (0, -1, "~", ember_color),
            (1, -1, "~", flash_color),
            (1, 0, "*", ember_color),
            (1, 1, "~", flash_color),
            (0, 1, "~", ember_color),
            (-1, 1, "~", flash_color),
            (-1, 0, "*", ember_color),
            (-1, -1, "~", flash_color),
        ):
            x = center_x + dx
            y = center_y + dy
            if world.in_bounds(x, y):
                animations.append(AnimationEvent(x, y, glyph, color, 220))

        return animations

    def _cast_magic_bolt(self, world: World, option) -> ActionResult:
        if self.target is None or self.target not in world.entities:
            return ActionResult(delay_ms=70, message=f"No target for {option.name}.")

        distance = max(abs(self.target.x - self.e.x), abs(self.target.y - self.e.y))
        if distance > option.range:
            return ActionResult(delay_ms=70, message=f"{self.target.get(Name).value if self.target.get(Name) else 'target'} is out of range.")

        path = trace_line((self.e.x, self.e.y), (self.target.x, self.target.y))
        if len(path) < 2:
            return ActionResult(delay_ms=70, message=f"No target for {option.name}.")

        hp = self.target.get(Health)
        if hp is None:
            return ActionResult(delay_ms=70, message=f"{option.name} has no effect.")

        hp.hp = max(0, hp.hp - option.damage)
        caster_name = self.e.get(Name).value if self.e.get(Name) else "caster"
        target_name = self.target.get(Name).value if self.target.get(Name) else "target"

        result = ActionResult(
            delay_ms=140,
            message=f"{caster_name} casts {option.name} at {target_name} for {option.damage}.",
            projectiles=[ProjectilePath(path=path, glyph=option.glyph, color=CAST_COLOR, duration_ms=280)],
            animations=[AnimationEvent(self.target.x, self.target.y, "+", HIT_COLOR, 220)],
        )

        if hp.hp <= 0:
            result.follow_up_actions.append(Die(self.target))

        if self.target.get(Channeling) is not None:
            result.follow_up_actions.append(CancelChannel(self.target, "Your channel is interrupted."))

        return result

    def _cast_flame_wheel(self, world: World, option) -> ActionResult:
        caster_name = self.e.get(Name).value if self.e.get(Name) else "caster"
        message = f"{caster_name} unleashes {option.name}."
        result = ActionResult(delay_ms=140, message=message)

        wheel_offsets = [
            (0, -1),
            (1, -1),
            (1, 0),
            (1, 1),
            (0, 1),
            (-1, 1),
            (-1, 0),
            (-1, -1),
        ]
        wheel_positions = [(self.e.x, self.e.y)]
        for dx, dy in wheel_offsets:
            x = self.e.x + dx
            y = self.e.y + dy
            if world.in_bounds(x, y):
                wheel_positions.append((x, y))

        for x, y in wheel_positions:
            result.animations.append(AnimationEvent(x, y, "~", (255, 140, 70), 240))

        for entity in list(world.entities):
            if entity is self.e:
                continue

            distance = max(abs(entity.x - self.e.x), abs(entity.y - self.e.y))
            if distance > option.radius:
                continue

            hp = entity.get(Health)
            if hp is None:
                continue

            hp.hp = max(0, hp.hp - option.damage)
            result.animations.append(AnimationEvent(entity.x, entity.y, "+", (255, 120, 60), 220))

            burning = entity.get(Burning)
            if burning is None:
                entity.add(Burning(option.burn_turns, option.burn_damage))
            else:
                burning.turns_remaining = max(burning.turns_remaining, option.burn_turns)
                burning.damage_per_turn = max(burning.damage_per_turn, option.burn_damage)

            if entity.get(Channeling) is not None:
                result.follow_up_actions.append(CancelChannel(entity, "Your channel is interrupted by the flames."))

            if hp.hp <= 0:
                result.follow_up_actions.append(Die(entity))

        return result

    def _start_channel(self, world: World, option) -> ActionResult:
        if self.target is None or self.target not in world.entities:
            return ActionResult(delay_ms=70, message=f"No target for {option.name}.")

        distance = max(abs(self.target.x - self.e.x), abs(self.target.y - self.e.y))
        if distance > option.range:
            return ActionResult(delay_ms=70, message=f"{self.target.get(Name).value if self.target.get(Name) else 'target'} is out of range.")

        path = trace_line((self.e.x, self.e.y), (self.target.x, self.target.y))
        if len(path) < 2:
            return ActionResult(delay_ms=70, message=f"No target for {option.name}.")

        caster_name = self.e.get(Name).value if self.e.get(Name) else "caster"
        target_name = self.target.get(Name).value if self.target.get(Name) else "target"

        existing = self.e.get(Channeling)
        if existing is not None:
            self.e._components.remove(existing)

        self.e.add(Channeling(option, self.target, option.channel_turns, self.e.x, self.e.y))
        return ActionResult(
            delay_ms=120,
            message=f"{caster_name} begins channeling {option.name} at {target_name}.",
            projectiles=[ProjectilePath(path=path, glyph=option.glyph, color=(170, 90, 255), duration_ms=220)],
            animations=[AnimationEvent(self.e.x, self.e.y, "~", (170, 90, 255), 220)],
            follow_up_actions=[ApplyStatusEffects()],
        )
