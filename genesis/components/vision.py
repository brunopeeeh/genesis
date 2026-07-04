# genesis/components/vision.py

from dataclasses import dataclass

from genesis.ecs.component import Component


@dataclass
class Vision(Component):
    radius: int = 6
