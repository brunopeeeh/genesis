# genesis/components/identity.py

from dataclasses import dataclass
from typing import Tuple

from genesis.ecs.component import Component


@dataclass
class Identity(Component):
    name: str = ""
    generation: int = 1
    parent_ids: Tuple[int, ...] = ()
