from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from actions.action import Action


@dataclass(slots=True)
class AnimationEvent:
    x: int
    y: int
    glyph: str
    color: tuple[int, int, int]
    duration_ms: int = 220


@dataclass(slots=True)
class ProjectileEvent:
    path: list[tuple[int, int]]
    glyph: str
    color: tuple[int, int, int]
    duration_ms: int = 280


@dataclass(slots=True)
class ActionResult:
    delay_ms: int = 100
    message: str = ""
    animations: list[AnimationEvent] = field(default_factory=list)
    projectiles: list[ProjectileEvent] = field(default_factory=list)
    follow_up_actions: list["Action"] = field(default_factory=list)
