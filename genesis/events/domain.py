# genesis/events/domain.py

from dataclasses import dataclass, field
from typing import Optional, Tuple

from .event import Event


@dataclass
class AgentDied(Event):
    entity_id: int = 0
    reason: str = ""
    x: int = 0
    y: int = 0


@dataclass
class ChildBorn(Event):
    child_id: int = 0
    parent_ids: Tuple[int, ...] = ()
    generation: int = 1
    x: int = 0
    y: int = 0


@dataclass
class EatCompleted(Event):
    entity_id: int = 0
    food_id: int = 0
    nutrition: float = 0.0


@dataclass
class EmotionChanged(Event):
    entity_id: int = 0
    valence: float = 0.0
    delta: float = 0.0


@dataclass
class BeliefChanged(Event):
    entity_id: int = 0
    concept: str = ""
    old_value: float = 0.0
    new_value: float = 0.0


@dataclass
class MemoryCreated(Event):
    entity_id: int = 0
    kind: str = ""
    subject_id: Optional[int] = None


@dataclass
class GoalSelected(Event):
    entity_id: int = 0
    goal: str = ""
    utility: float = 0.0


@dataclass
class NeedBecameCritical(Event):
    entity_id: int = 0
    need: str = ""
    value: float = 0.0


@dataclass
class LifecycleAdvanced(Event):
    entity_id: int = 0
    species: str = ""
    stage: str = ""


@dataclass
class LifecycleCompleted(Event):
    entity_id: int = 0
    species: str = ""
    x: int = 0
    y: int = 0


@dataclass
class WeatherChanged(Event):
    condition: str = ""
    intensity: float = 0.0
