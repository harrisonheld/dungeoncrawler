from actions.action import Action
from actions.apply_status_effects import ApplyStatusEffects
from actions.cancel_channel import CancelChannel
from actions.die import Die
from actions.explode_barrel import ExplodeBarrel
from actions.ranged import ProjectilePath, path_is_clear, radius_animation_events, trace_line
from actions.result import ActionResult, AnimationEvent
from components.bleeding import Bleeding
from components.ammo import Ammo
from components.burning import Burning
from components.channeling import Channeling
from components.equipment import Equipment
from components.explosive_barrel import ExplosiveBarrel
from components.health import Health
from components.inventory import Inventory
from components.name import Name
from components.spellbook import SpellBook
from entities.entity import Entity
from world.items import all_ammo_items_for_player, ammo_is_usable
from world.world import World


CAST_COLOR = (158, 90, 230)
HIT_COLOR = (220, 64, 64)


class CastRanged(Action):
    def __init__(self, e: Entity, target: Entity | None = None, target_x: int | None = None, target_y: int | None = None):
        self.e = e
        self.target = target
        self.target_x = target_x
        self.target_y = target_y

    def _target_position(self) -> tuple[int, int] | None:
        if self.target is not None:
            return self.target.x, self.target.y
        if self.target_x is not None and self.target_y is not None:
            return self.target_x, self.target_y
        return None

    def perform(self, world: World) -> ActionResult:
        if self.e not in world.entities:
            return ActionResult()

        equipment = self.e.get(Equipment)
        spellbook = self.e.get(SpellBook)
        if equipment is not None and equipment.ranged_mode in ("ammo", "weapon"):
            return self._cast_thrown_weapon(world, equipment)

        if spellbook is None:
            if equipment is not None and all_ammo_items_for_player(world, self.e):
                return self._cast_thrown_weapon(world, equipment)
            return ActionResult(delay_ms=70, message="No ranged option equipped.")

        option = spellbook.current()
        if option is None:
            return ActionResult(delay_ms=70, message="No ranged option equipped.")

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

        target_position = self._target_position()
        if target_position is None:
            return ActionResult(delay_ms=70, message=f"No target for {selected.get(Name).value if selected.get(Name) else 'ammo'}.")

        target_x, target_y = target_position
        distance = max(abs(target_x - self.e.x), abs(target_y - self.e.y))
        if distance > ammo.range:
            target_name = self.target.get(Name).value if self.target is not None and self.target.get(Name) else "target"
            return ActionResult(delay_ms=70, message=f"{target_name} is out of range.")

        if not path_is_clear(world, self.e, Entity(target_x, target_y)):
            return ActionResult(delay_ms=70, message="The path is blocked.")

        path = trace_line((self.e.x, self.e.y), (target_x, target_y))
        if len(path) < 2:
            return ActionResult(delay_ms=70, message="No target.")

        target_name = self.target.get(Name).value if self.target is not None and self.target.get(Name) else "target"
        caster_name = self.e.get(Name).value if self.e.get(Name) else "caster"
        result = ActionResult(
            delay_ms=140,
            message=f"{caster_name} throws {selected.get(Name).value if selected.get(Name) else 'ammo'} at {target_name} for {ammo.damage}.",
            projectiles=[ProjectilePath(path=path, glyph=ammo.glyph, color=ammo.color, duration_ms=280)],
            animations=[],
        )

        if ammo.radius > 0:
            result.animations.extend(self._build_explosion_animations(world, ammo, target_x, target_y))

        self._apply_area_damage(world, result, ammo, target_x, target_y)

        ammo.quantity -= 1
        if ammo.quantity <= 0:
            inventory = self.e.get(Inventory)
            if inventory is not None and selected in inventory.items:
                inventory.items.remove(selected)
            elif selected in world.entities:
                world.remove(selected)

        return result

    def _build_explosion_animations(self, world: World, ammo: Ammo, center_x: int, center_y: int) -> list[AnimationEvent]:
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

    def _apply_area_damage(self, world: World, result: ActionResult, ammo: Ammo, center_x: int, center_y: int) -> None:
        for entity in list(world.entities):
            if max(abs(entity.x - center_x), abs(entity.y - center_y)) > ammo.radius:
                continue

            hp = entity.get(Health)
            if hp is None:
                continue

            hp.hp = max(0, hp.hp - ammo.damage)
            if ammo.bleed_turns > 0 and ammo.bleed_stacks > 0:
                bleeding = entity.get(Bleeding)
                if bleeding is None:
                    entity.add(Bleeding(ammo.bleed_turns, ammo.bleed_stacks, ammo.bleed_damage_per_stack))
                else:
                    bleeding.turns_remaining = max(bleeding.turns_remaining, ammo.bleed_turns)
                    bleeding.stacks += ammo.bleed_stacks
                    bleeding.damage_per_stack = max(bleeding.damage_per_stack, ammo.bleed_damage_per_stack)

            result.animations.append(AnimationEvent(entity.x, entity.y, "+", ammo.color, 220))

            if entity.get(ExplosiveBarrel) is not None:
                result.follow_up_actions.append(ExplodeBarrel(entity))
            elif hp.hp <= 0:
                result.follow_up_actions.append(Die(entity))

    def _cast_magic_bolt(self, world: World, option) -> ActionResult:
        target_position = self._target_position()
        if target_position is None:
            return ActionResult(delay_ms=70, message=f"No target for {option.name}.")

        target_x, target_y = target_position
        distance = max(abs(target_x - self.e.x), abs(target_y - self.e.y))
        if distance > option.range:
            target_name = self.target.get(Name).value if self.target is not None and self.target.get(Name) else "target"
            return ActionResult(delay_ms=70, message=f"{target_name} is out of range.")

        if not path_is_clear(world, self.e, Entity(target_x, target_y)):
            return ActionResult(delay_ms=70, message="The path is blocked.")

        path = trace_line((self.e.x, self.e.y), (target_x, target_y))
        if len(path) < 2:
            return ActionResult(delay_ms=70, message=f"No target for {option.name}.")

        target_entity = self.target
        if target_entity is None:
            for entity in world.entities:
                if entity.x == target_x and entity.y == target_y and entity.get(Health) is not None:
                    target_entity = entity
                    break

        if target_entity is None:
            return ActionResult(delay_ms=70, message=f"{option.name} has no effect.")

        hp = target_entity.get(Health)
        if hp is None:
            return ActionResult(delay_ms=70, message=f"{option.name} has no effect.")

        hp.hp = max(0, hp.hp - option.damage)
        caster_name = self.e.get(Name).value if self.e.get(Name) else "caster"
        target_name = target_entity.get(Name).value if target_entity.get(Name) else "target"

        result = ActionResult(
            delay_ms=140,
            message=f"{caster_name} casts {option.name} at {target_name} for {option.damage}.",
            projectiles=[ProjectilePath(path=path, glyph=option.glyph, color=CAST_COLOR, duration_ms=280)],
            animations=[AnimationEvent(target_x, target_y, "+", HIT_COLOR, 220)],
        )

        if hp.hp <= 0:
            result.follow_up_actions.append(Die(target_entity))

        if target_entity.get(Channeling) is not None:
            result.follow_up_actions.append(CancelChannel(target_entity, "Your channel is interrupted."))

        return result

    def _cast_flame_wheel(self, world: World, option) -> ActionResult:
        caster_name = self.e.get(Name).value if self.e.get(Name) else "caster"
        message = f"{caster_name} unleashes {option.name}."
        result = ActionResult(delay_ms=140, message=message)

        result.animations.extend(
            radius_animation_events(
                self.e.x,
                self.e.y,
                option.radius,
                world,
                center_glyph="*",
                ring_glyph="~",
                center_color=(255, 180, 110),
                ring_color=(255, 140, 70),
                duration_ms=240,
            )
        )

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

            if entity.get(ExplosiveBarrel) is not None:
                result.follow_up_actions.append(ExplodeBarrel(entity))
                continue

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
