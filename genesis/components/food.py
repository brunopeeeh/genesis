# genesis/components/food.py

from dataclasses import dataclass

from genesis.ecs.component import Component


@dataclass
class Food(Component):
    nutrition: float = 0.35
