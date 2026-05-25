from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, TypeVar


T = TypeVar("T")


def cycle_index(index: int, step: int, count: int) -> int:
    if count <= 0:
        return 0

    return (index + step) % count


@dataclass
class SelectionCursor(Generic[T]):
    items: list[T]
    index: int = 0

    def current(self) -> T | None:
        if not self.items:
            return None

        return self.items[self.index % len(self.items)]

    def cycle(self, step: int) -> T | None:
        self.index = cycle_index(self.index, step, len(self.items))
        return self.current()
