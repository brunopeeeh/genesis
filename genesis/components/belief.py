# genesis/components/belief.py

from dataclasses import dataclass, field
from typing import Dict

from genesis.ecs.component import Component


@dataclass
class Beliefs(Component):
    """
    Crenças como pesos numéricos sobre conceitos.
    Ex.: {"food_priority": 1.4} → este agente aprendeu que comida
    é escassa e o cérebro (Utility) pondera isso — sem if, sem texto.
    """

    weights: Dict[str, float] = field(default_factory=dict)

    def get(self, concept, default=1.0):
        return self.weights.get(concept, default)

    def set(self, concept, value):
        self.weights[concept] = value
