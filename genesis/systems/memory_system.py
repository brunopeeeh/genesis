# genesis/systems/memory_system.py

from genesis.components.memory import MemoryStore
from genesis.ecs.query import Query
from genesis.ecs.system import System

DECAY = 0.998
FORGET_BELOW = 0.05


class MemorySystem(System):
    """Memórias perdem saliência com o tempo; as fracas são esquecidas."""

    def update(self, world):
        for eid, store in Query(world).all(MemoryStore):
            for memory in store.memories:
                memory.salience *= DECAY
            store.memories = [
                m for m in store.memories if m.salience >= FORGET_BELOW
            ]
