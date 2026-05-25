from __future__ import annotations

from dataclasses import dataclass

from components.base import Component


@dataclass
class ExplosiveBarrel(Component):
    explosion_damage: int = 5
    explosion_radius: int = 1