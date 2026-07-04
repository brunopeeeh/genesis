# genesis/commands/attack_command.py

from dataclasses import dataclass

from genesis.components.body import Body
from genesis.components.emotion import Emotion
from genesis.components.position import Position
from genesis.resources.space import Grid2D

from .command import Command


@dataclass
class AttackCommand(Command):
    """Agride outro agente adjacente. Custa saúde da vítima e agita ambos."""

    target_id: int = 0
    damage: float = 0.15

    def tick(self, world, entity_id):
        my_pos = world.get(entity_id, Position)
        target_pos = world.get(self.target_id, Position)
        target_body = world.get(self.target_id, Body)
        if my_pos is None or target_pos is None or target_body is None:
            return True

        if Grid2D.chebyshev(my_pos.x, my_pos.y, target_pos.x, target_pos.y) > 1:
            return True  # fora de alcance: falha

        target_body.health = max(0.0, target_body.health - self.damage)
        target_body.dying_of = "violence"

        for eid in (entity_id, self.target_id):
            emotion = world.get(eid, Emotion)
            if emotion is not None:
                emotion.arousal = min(1.0, emotion.arousal + 0.3)
                emotion.valence = max(-1.0, emotion.valence - 0.2)
        return True
