# genesis/observability/snapshot.py

import dataclasses
import hashlib
import json
from collections import deque

from genesis.components.body import Body
from genesis.components.brain import Brain
from genesis.components.food import Food
from genesis.components.species import Species
from genesis.ecs.query import Query
from genesis.ecs.resource import Resource
from genesis.ecs.system import System
from genesis.events.bus import EventBus
from genesis.events.causal import CausalGraph
from genesis.events.history import EventHistory
from genesis.resources.clock import Clock
from genesis.resources.configuration import SimulationConfig
from genesis.resources.random import RandomSource

from .manifest import Manifest

# Observabilidade não é estado da simulação: fica fora do hash.
_EXCLUDED_RESOURCES = (EventBus, EventHistory, CausalGraph, Manifest)


def _jsonable(value):
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        data = {"__type__": type(value).__name__}
        for field in dataclasses.fields(value):
            data[field.name] = _jsonable(getattr(value, field.name))
        return data
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, deque)):
        return [_jsonable(v) for v in value]
    if isinstance(value, float):
        return round(value, 9)
    if isinstance(value, (str, int, bool)) or value is None:
        return value
    if hasattr(value, "__dict__"):
        data = {"__type__": type(value).__name__}
        for key, attr in sorted(value.__dict__.items()):
            if key.startswith("_"):
                continue
            data[key] = _jsonable(attr)
        return data
    return repr(value)


def serialize_world(world):
    """Estado completo da simulação como dicionário estável."""
    components = {}
    for ctype in sorted(world.components, key=lambda c: c.__qualname__):
        store = world.components[ctype]
        if not store:
            continue
        components[ctype.__qualname__] = {
            str(eid): _jsonable(store[eid]) for eid in sorted(store)
        }

    resources = {}
    for rtype in sorted(world.resources, key=lambda r: r.__qualname__):
        resource = world.resources[rtype]
        if isinstance(resource, _EXCLUDED_RESOURCES):
            continue
        if isinstance(resource, RandomSource):
            resources[rtype.__qualname__] = {
                "seed": resource.seed,
                "state": resource.state_signature(),
            }
            continue
        resources[rtype.__qualname__] = _jsonable(resource)

    from .snapshot import SnapshotStore  # evita ciclo em import parcial
    resources.pop(SnapshotStore.__qualname__, None)

    return {
        "next_entity_id": world._next_id,
        "entities": sorted(world.entities),
        "components": components,
        "resources": resources,
    }


def state_hash(world):
    payload = json.dumps(serialize_world(world), sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()


class SnapshotStore(Resource):
    def __init__(self):
        self.snapshots = []

    def latest(self):
        return self.snapshots[-1] if self.snapshots else None


class SnapshotSystem(System):
    """
    Fotografa a simulação a cada N ticks: hash do estado + censo.
    Desligado no perfil macro (interval=0 → nunca é registrado).
    """

    def __init__(self, interval=100):
        self.interval = interval

    def update(self, world):
        if self.interval <= 0:
            return
        clock = world.get_resource(Clock)
        if clock.tick == 0 or clock.tick % self.interval != 0:
            return

        store = world.try_resource(SnapshotStore)
        if store is None:
            return

        query = Query(world)
        agents = sum(1 for _ in query.all(Body, Brain))
        foods = sum(1 for _ in query.all(Food))
        trees = sum(
            1 for _, species in query.all(Species) if species.kind == "tree"
        )

        store.snapshots.append({
            "tick": clock.tick,
            "hash": state_hash(world),
            "agents": agents,
            "trees": trees,
            "food": foods,
        })
