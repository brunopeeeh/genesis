# tests/test_memory.py

from genesis.components.belief import Beliefs
from genesis.components.body import Body
from genesis.components.food import Food
from genesis.components.memory import MemoryStore
from genesis.components.needs import Needs
from genesis.components.position import Position
from genesis.components.vision import Vision
from genesis.ecs.world import World
from genesis.resources.clock import Clock
from genesis.resources.space import Grid2D
from genesis.systems.memory_system import MemorySystem
from genesis.systems.perception_system import PerceptionSystem
from genesis.systems.reflection_system import ReflectionSystem
from genesis.systems.spatial_index_system import SpatialIndexSystem


def perceive(world):
    """No pipeline real o índice espacial é reconstruído antes da percepção."""
    SpatialIndexSystem().update(world)
    PerceptionSystem().update(world)


def make_world():
    world = World()
    world.add_resource(Clock())
    world.add_resource(Grid2D(16, 16))
    return world


def test_perception_creates_food_memory():
    world = make_world()
    agent = world.create_entity(
        Position(5, 5), Vision(radius=4), MemoryStore(), Needs(), Body()
    )
    world.create_entity(Position(7, 6), Food())

    perceive(world)

    memory = world.get(agent, MemoryStore)
    food_memories = memory.of_kind("food_seen")
    assert len(food_memories) == 1
    assert (food_memories[0].x, food_memories[0].y) == (7, 6)


def test_perception_respects_vision_radius():
    world = make_world()
    agent = world.create_entity(
        Position(0, 0), Vision(radius=2), MemoryStore(), Needs(), Body()
    )
    world.create_entity(Position(10, 10), Food())  # longe demais

    perceive(world)

    assert world.get(agent, MemoryStore).of_kind("food_seen") == []


def test_memories_decay_and_are_forgotten():
    world = make_world()
    agent = world.create_entity(MemoryStore())
    store = world.get(agent, MemoryStore)
    store.remember(0, "food_seen", 99, 1, 1, salience=0.06)

    system = MemorySystem()
    for _ in range(200):
        system.update(world)

    assert store.memories == []


def test_reflection_raises_food_priority_when_food_is_scarce():
    world = make_world()
    clock = world.get_resource(Clock)
    agent = world.create_entity(
        Position(5, 5), MemoryStore(), Beliefs()
    )

    clock.tick = 100  # dia fechado, hora de refletir
    ReflectionSystem().update(world)

    beliefs = world.get(agent, Beliefs)
    # nenhuma comida vista → crença de escassez sobe acima do neutro
    assert beliefs.get("food_priority") > 1.0
