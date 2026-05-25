from dataclasses import dataclass, field

from components.base import Component


@dataclass(frozen=True)
class Spell:
    name: str
    damage: int
    range: int
    glyph: str = "~"
    color: tuple[int, int, int] = (155, 90, 230)
    kind: str = "spell"
    cast_style: str = "targeted"
    radius: int = 0
    burn_turns: int = 0
    burn_damage: int = 0
    channel_turns: int = 0


@dataclass
class SpellBook(Component):
    spells: list[Spell] = field(default_factory=list)
    selected_index: int = 0

    def current(self) -> Spell | None:
        if not self.spells:
            return None

        return self.spells[self.selected_index % len(self.spells)]
