# tests/test_lifecycle.py

from genesis.components.food import Food
from genesis.components.lifecycle import Lifecycle, Stage
from genesis.components.position import Position
from genesis.components.species import Species
from genesis.ecs.query import Query
from genesis.ecs.world import World
from genesis.events.bus import EventBus
from genesis.events.domain import LifecycleAdvanced, LifecycleCompleted
from genesis.events.history import EventHistory
from genesis.resources.clock import Clock
from genesis.resources.random import RandomSource
from genesis.resources.space import Grid2D
from genesis.resources.stats import Stats
from genesis.systems.flora_system import FloraSystem, tree_stages
from genesis.systems.lifecycle_system import LifecycleSystem


def make_world():
    world = World()
    history = EventHistory()
    bus = EventBus(history=history)
    clock = Clock()
    bus.attach_clock(clock)
    world.add_resource(clock)
    world.add_resource(bus)
    world.add_resource(history)
    world.add_resource(RandomSource(seed=7))
    world.add_resource(Grid2D(16, 16))
    world.add_resource(Stats())
    return world, history


def test_stages_advance_and_publish_events():
    world, history = make_world()
    world.create_entity(
        Lifecycle(stages=[Stage("a", 2), Stage("b", 2)]),
    )

    system = LifecycleSystem()
    system.update(world)
    assert history.count(LifecycleAdvanced) == 0
    system.update(world)
    assert history.count(LifecycleAdvanced) == 1


def test_cycle_completion_destroys_entity():
    world, history = make_world()
    entity = world.create_entity(
        Position(3, 3),
        Lifecycle(stages=[Stage("only", 1)]),
    )

    LifecycleSystem().update(world)

    assert not world.entity_exists(entity)
    assert history.count(LifecycleCompleted) == 1


def test_fruiting_tree_spawns_food():
    world, _ = make_world()
    lifecycle = Lifecycle(stages=tree_stages())
    lifecycle.index = 2  # mature; próximo estágio é fruiting
    lifecycle.timer = lifecycle.current.duration - 1
    world.create_entity(Position(8, 8), Species("tree"), lifecycle)

    flora = FloraSystem()
    flora.register(world)
    LifecycleSystem().update(world)

    foods = list(Query(world).all(Food, Position))
    assert len(foods) >= 1


def test_soil_stage_fertilizes_ground():
    world, _ = make_world()
    grid = world.get_resource(Grid2D)
    before = grid.fertility_at(4, 4)

    lifecycle = Lifecycle(stages=[Stage("decaying", 1), Stage("soil", 5)])
    world.create_entity(Position(4, 4), Species("corpse"), lifecycle)

    flora = FloraSystem()
    flora.register(world)
    LifecycleSystem().update(world)  # decaying termina → entra em soil

    assert grid.fertility_at(4, 4) > before
