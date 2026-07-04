# tests/test_world.py

from genesis.components.position import Position
from genesis.components.needs import Needs
from genesis.ecs.query import Query
from genesis.ecs.world import World
from genesis.resources.clock import Clock


def test_create_and_destroy_entity():
    world = World()
    entity = world.create_entity(Position(3, 4))

    assert world.entity_exists(entity)
    assert world.get(entity, Position).x == 3

    world.destroy_entity(entity)
    assert not world.entity_exists(entity)
    assert world.get(entity, Position) is None


def test_destroy_removes_all_components():
    world = World()
    entity = world.create_entity(Position(0, 0), Needs())
    world.destroy_entity(entity)

    assert world.get(entity, Position) is None
    assert world.get(entity, Needs) is None


def test_query_intersects_component_types():
    world = World()
    both = world.create_entity(Position(0, 0), Needs())
    world.create_entity(Position(1, 1))  # só Position

    rows = list(Query(world).all(Position, Needs))
    assert len(rows) == 1
    assert rows[0][0] == both.id


def test_query_iterates_in_entity_id_order():
    world = World()
    ids = [world.create_entity(Position(i, 0)).id for i in range(10)]

    seen = [eid for eid, _ in Query(world).all(Position)]
    assert seen == sorted(ids)


def test_resources_roundtrip():
    world = World()
    world.add_resource(Clock(tick=7))

    assert world.get_resource(Clock).tick == 7
    assert world.try_resource(Position) is None
