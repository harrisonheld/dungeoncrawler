from __future__ import annotations

from dataclasses import dataclass

from components.base import Component
from components.spellbook import Spell


@dataclass
class SpellPage(Component):
    spell: Spell