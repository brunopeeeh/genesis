# tests/test_needs.py

from genesis.components.body import Body
from genesis.components.needs import Needs
from genesis.ecs.world import World
from genesis.events.bus import EventBus
from genesis.events.domain import NeedBecameCritical
from genesis.events.history import EventHistory
from genesis.systems.needs_system import NeedsSystem


def make_world():
    world = World()
    history = EventHistory()
    world.add_resource(EventBus(history=history))
    world.add_resource(history)
    return world, history


def test_hunger_grows_and_energy_drops():
    world, _ = make_world()
    entity = world.create_entity(Body(), Needs(hunger=0.2, energy=0.9))

    NeedsSystem().update(world)

    needs = world.get(entity, Needs)
    assert needs.hunger > 0.2
    assert needs.energy < 0.9


def test_sleeping_slows_hunger_and_preserves_energy():
    world, _ = make_world()
    awake = world.create_entity(Body(), Needs(hunger=0.2, energy=0.9))
    asleep = world.create_entity(
        Body(), Needs(hunger=0.2, energy=0.9, asleep=True)
    )

    system = NeedsSystem()
    for _ in range(100):
        system.update(world)

    needs_awake = world.get(awake, Needs)
    needs_asleep = world.get(asleep, Needs)
    assert needs_asleep.hunger < needs_awake.hunger
    assert needs_asleep.energy == 0.9  # dormindo não gasta energia


def test_starvation_corrodes_health():
    world, _ = make_world()
    entity = world.create_entity(Body(), Needs(hunger=1.0))

    system = NeedsSystem()
    for _ in range(50):
        system.update(world)

    body = world.get(entity, Body)
    assert body.health < 1.0
    assert body.dying_of == "starvation"


def test_critical_event_fires_once():
    world, history = make_world()
    world.create_entity(Body(), Needs(hunger=0.85))

    system = NeedsSystem()
    system.update(world)
    system.update(world)

    events = history.by_type(NeedBecameCritical)
    assert len([e for e in events if e.need == "hunger"]) == 1
