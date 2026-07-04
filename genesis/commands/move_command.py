# genesis/commands/move_command.py

from dataclasses import dataclass

from genesis.components.motion import MoveOrder
from genesis.components.position import Position

from .command import Command


@dataclass
class MoveCommand(Command):
    """
    Vai até (target_x, target_y). Só declara a intenção (MoveOrder);
    quem move de fato é o MovementSystem, que conhece o terreno.
    """

    target_x: int = 0
    target_y: int = 0

    def start(self, world, entity_id):
        world.add_component(entity_id, MoveOrder(self.target_x, self.target_y))

    def tick(self, world, entity_id):
        position = world.get(entity_id, Position)
        if position is None:
            return True
        arrived = not world.has(entity_id, MoveOrder)
        return arrived
