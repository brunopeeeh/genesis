# genesis/events/event.py

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Event:
    """
    Base de todos os eventos da simulação.

    `id`, `tick` e `cause_id` são preenchidos pelo EventBus no publish.
    `cause_id` liga este evento ao evento que o causou — é a aresta
    do CausalGraph.
    """

    id: int = field(default=0, init=False)
    tick: int = field(default=0, init=False)
    cause_id: Optional[int] = field(default=None, init=False)
