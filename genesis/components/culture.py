# genesis/components/culture.py

from dataclasses import dataclass, field
from typing import Dict

from genesis.ecs.component import Component


@dataclass
class Culture(Component):
    """
    Traços culturais transmitidos socialmente (não geneticamente).
    A cultura emerge quando a reflexão difunde crenças entre vizinhos.
    """

    traits: Dict[str, float] = field(default_factory=dict)
