# genesis/components/position.py

from dataclasses import dataclass

from genesis.ecs.component import Component


@dataclass
class Position(Component):
    x: int = 0
    y: int = 0
