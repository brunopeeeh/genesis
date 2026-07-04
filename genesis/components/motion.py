# genesis/components/motion.py

from dataclasses import dataclass

from genesis.ecs.component import Component


@dataclass
class MoveOrder(Component):
    """
    Intenção de movimento. Criada por MoveCommand, consumida pelo
    MovementSystem — o comando não sabe como o espaço funciona.
    """

    target_x: int = 0
    target_y: int = 0
    progress: float = 0.0
