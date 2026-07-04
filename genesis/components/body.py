# genesis/components/body.py

from dataclasses import dataclass

from genesis.ecs.component import Component


@dataclass
class Body(Component):
    """
    Corpo físico de um agente. Tempo em ticks (100 ticks = 1 dia).
    """

    age: int = 0
    mature_age: int = 1200
    lifespan: int = 8000
    health: float = 1.0
    speed: float = 1.0
    fertility_cooldown: int = 0
    dying_of: str = ""
