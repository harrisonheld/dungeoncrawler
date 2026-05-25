from __future__ import annotations

from collections import deque
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from actions.action import Action

class ActionQueue:
    def __init__(self):
        self.q: deque[Action] = deque()

    def push(self, a: Action) -> None:
        self.q.append(a)

    def pop(self) -> Action:
        return self.q.popleft()

    def empty(self) -> bool:
        return not self.q
