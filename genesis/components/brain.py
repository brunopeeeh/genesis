# genesis/components/brain.py

from dataclasses import dataclass, field
from typing import Any, List, Optional

from genesis.ecs.component import Component


@dataclass
class Brain(Component):
    """
    Estado cognitivo do agente. O conteúdo é preenchido pelo
    PlanningSystem (Utility) e consumido pelo ActionSystem (Executor).
    O cérebro pensa matematicamente: goal é um rótulo, utility um
    número, plan uma fila de comandos.
    """

    goal: str = "idle"
    utility: float = 0.0
    plan: List[Any] = field(default_factory=list)
    current_command: Optional[Any] = None
    goal_event_id: Optional[int] = None

    @property
    def busy(self):
        return self.current_command is not None or bool(self.plan)
