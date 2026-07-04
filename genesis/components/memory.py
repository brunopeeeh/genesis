# genesis/components/memory.py

from dataclasses import dataclass, field
from typing import List, Optional

from genesis.ecs.component import Component


@dataclass
class Memory:
    """Uma memória individual. Valor puro, não é Component."""

    tick: int
    kind: str                       # "food_seen", "agent_seen", ...
    subject_id: Optional[int]
    x: int
    y: int
    salience: float = 1.0


@dataclass
class MemoryStore(Component):
    """
    Memória de um agente. Capacidade limitada: lembrar tem custo.
    """

    memories: List[Memory] = field(default_factory=list)
    capacity: int = 64

    def remember(self, tick, kind, subject_id, x, y, salience=1.0):
        """
        Registra uma memória. Se já existe memória do mesmo
        assunto/tipo, apenas a reforça. Retorna True se é nova.
        """
        for memory in self.memories:
            if memory.kind == kind and memory.subject_id == subject_id:
                memory.tick = tick
                memory.x = x
                memory.y = y
                memory.salience = min(1.0, memory.salience + 0.3)
                return False

        self.memories.append(Memory(tick, kind, subject_id, x, y, salience))
        if len(self.memories) > self.capacity:
            # esquece a memória menos saliente
            weakest = min(
                range(len(self.memories)),
                key=lambda i: (self.memories[i].salience, self.memories[i].tick),
            )
            self.memories.pop(weakest)
        return True

    def of_kind(self, kind):
        return [m for m in self.memories if m.kind == kind]

    def forget_at(self, kind, x, y):
        self.memories = [
            m for m in self.memories
            if not (m.kind == kind and m.x == x and m.y == y)
        ]
