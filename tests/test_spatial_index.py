# tests/test_spatial_index.py

from genesis.components.position import Position
from genesis.ecs.world import World
from genesis.resources.space import Grid2D


def _index_from(world, grid):
    grid.rebuild_index(world.get_component(Position))


def test_entities_within_respects_chebyshev_radius():
    world = World()
    grid = Grid2D(10, 10)
    center = world.create_entity(Position(5, 5))
    near = world.create_entity(Position(7, 3))     # chebyshev = 2
    far = world.create_entity(Position(9, 5))      # chebyshev = 4
    _index_from(world, grid)

    found = grid.entities_within(5, 5, 2)
    assert center.id in found
    assert near.id in found
    assert far.id not in found


def test_entities_within_returns_sorted_ids():
    world = World()
    grid = Grid2D(10, 10)
    ids = [world.create_entity(Position(2, 2)).id for _ in range(5)]
    _index_from(world, grid)

    found = grid.entities_within(2, 2, 1)
    assert found == sorted(ids)


def test_entities_within_clamps_at_world_borders():
    world = World()
    grid = Grid2D(6, 6)
    corner = world.create_entity(Position(0, 0))
    opposite = world.create_entity(Position(5, 5))
    _index_from(world, grid)

    found = grid.entities_within(0, 0, 3)
    assert found == [corner.id]
    assert grid.entities_within(5, 5, 2) == [opposite.id]


def test_rebuild_reflects_movement_and_destruction():
    world = World()
    grid = Grid2D(8, 8)
    mover = world.create_entity(Position(1, 1))
    doomed = world.create_entity(Position(1, 1))
    _index_from(world, grid)
    assert grid.entities_within(1, 1, 0) == [mover.id, doomed.id]

    world.get(mover, Position).x = 6
    world.get(mover, Position).y = 6
    world.destroy_entity(doomed)
    _index_from(world, grid)

    assert grid.entities_within(1, 1, 1) == []
    assert grid.entities_within(6, 6, 0) == [mover.id]


def test_index_stays_out_of_state_hash():
    """O índice é cache derivado — não pode contaminar o snapshot."""
    from genesis.observability.snapshot import state_hash
    from genesis.resources.configuration import SimulationConfig
    from genesis.simulation.builder import build_world

    world = build_world(SimulationConfig.micro())
    grid = world.get_resource(Grid2D)

    before = state_hash(world)
    grid.rebuild_index(world.get_component(Position))
    after = state_hash(world)
    assert before == after
