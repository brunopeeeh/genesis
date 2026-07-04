# genesis/components/emotion.py

from dataclasses import dataclass

from genesis.ecs.component import Component


@dataclass
class Emotion(Component):
    """
    Estado afetivo mínimo: valência (negativo/positivo) e ativação.
    Matemático, não linguístico.
    """

    valence: float = 0.0   # -1 .. +1
    arousal: float = 0.0   # 0 .. 1
    last_reported: float = 0.0
