# genesis/ecs/entity.py

from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class Entity:
    """
    Apenas representa um ID.
    Nada mais.
    """
    id: int

    def __repr__(self):
        return f"Entity({self.id})"