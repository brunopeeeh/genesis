# genesis/components/lifecycle.py

from dataclasses import dataclass, field
from typing import List

from genesis.ecs.component import Component


@dataclass
class Stage:
    name: str
    duration: int  # em ticks


@dataclass
class Lifecycle(Component):
    """
    A unidade básica da engine é o ciclo, não o agente.

    Árvore, fruto, cadáver, solo — tudo é uma sequência de estágios.
    O LifecycleSystem avança qualquer ciclo sem saber o que ele é;
    sistemas de domínio (ex.: FloraSystem) reagem aos eventos.
    """

    stages: List[Stage] = field(default_factory=list)
    index: int = 0
    timer: int = 0

    @property
    def current(self):
        return self.stages[self.index]

    @property
    def finished(self):
        return self.index >= len(self.stages)
