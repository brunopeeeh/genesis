# genesis/commands/remember_command.py

from dataclasses import dataclass
from typing import Optional

from genesis.components.memory import MemoryStore
from genesis.resources.clock import Clock

from .command import Command


@dataclass
class RememberCommand(Command):
    """Grava deliberadamente uma memória (ex.: marcar um local)."""

    kind: str = ""
    subject_id: Optional[int] = None
    x: int = 0
    y: int = 0

    def tick(self, world, entity_id):
        memory = world.get(entity_id, MemoryStore)
        if memory is not None:
            clock = world.get_resource(Clock)
            memory.remember(clock.tick, self.kind, self.subject_id, self.x, self.y)
        return True
