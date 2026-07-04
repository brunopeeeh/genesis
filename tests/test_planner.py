# tests/test_planner.py

from genesis.commands.eat_command import EatCommand
from genesis.commands.move_command import MoveCommand
from genesis.commands.sleep_command import SleepCommand
from genesis.components.belief import Beliefs
from genesis.components.body import Body
from genesis.components.brain import Brain
from genesis.components.food import Food
from genesis.components.memory import MemoryStore
from genesis.components.needs import Needs
from genesis.components.position import Position
from genesis.ecs.query import Query
from genesis.ecs.world import World
from genesis.resources.clock import Clock
from genesis.resources.random import RandomSource
from genesis.resources.space import Grid2D
from genesis.systems.action_system import ActionSystem
from genesis.systems.movement_system import MovementSystem
from genesis.systems.planning_system import PlanningSystem


def make_world():
    world = World()
    world.add_resource(Clock())
    world.add_resource(RandomSource(seed=1))
    world.add_resource(Grid2D(16, 16))
    return world


def make_agent(world, hunger=0.2, energy=0.9, food_memory=None):
    agent = world.create_entity(
        Position(2, 2), Body(), Brain(), Beliefs(),
        Needs(hunger=hunger, energy=energy), MemoryStore(),
    )
    if food_memory is not None:
        store = world.get(agent, MemoryStore)
        store.remember(0, "food_seen", None, *food_memory)
    return agent


def test_hungry_agent_with_food_memory_plans_to_eat():
    world = make_world()
    agent = make_agent(world, hunger=0.9, food_memory=(6, 6))

    PlanningSystem().update(world)

    brain = world.get(agent, Brain)
    assert brain.goal == "eat"
    assert isinstance(brain.plan[0], MoveCommand)
    assert isinstance(brain.plan[1], EatCommand)
    assert (brain.plan[0].target_x, brain.plan[0].target_y) == (6, 6)


def test_hungry_agent_without_knowledge_explores():
    world = make_world()
    agent = make_agent(world, hunger=0.9)

    PlanningSystem().update(world)

    brain = world.get(agent, Brain)
    assert brain.goal == "explore"
    assert isinstance(brain.plan[0], MoveCommand)


def test_exhausted_agent_plans_to_sleep():
    world = make_world()
    agent = make_agent(world, hunger=0.1, energy=0.05)

    PlanningSystem().update(world)

    brain = world.get(agent, Brain)
    assert brain.goal == "sleep"
    assert isinstance(brain.plan[0], SleepCommand)


def test_belief_shifts_the_decision():
    """Mesmos drives, crenças diferentes → decisões diferentes."""
    world = make_world()
    neutral = make_agent(world, hunger=0.55, energy=0.4, food_memory=(6, 6))
    scared = make_agent(world, hunger=0.55, energy=0.4, food_memory=(6, 6))
    world.get(scared, Beliefs).set("food_priority", 1.6)

    PlanningSystem().update(world)

    assert world.get(neutral, Brain).goal == "sleep"
    assert world.get(scared, Brain).goal == "eat"


def test_full_pipeline_agent_reaches_food_and_eats():
    """Integração: planejar → mover → comer, fome cai."""
    world = make_world()
    agent = make_agent(world, hunger=0.9, food_memory=(5, 2))
    world.create_entity(Position(5, 2), Food(nutrition=0.4))

    planning = PlanningSystem()
    action = ActionSystem()
    movement = MovementSystem()

    for _ in range(30):
        planning.update(world)
        action.update(world)
        movement.update(world)

    # comeu: fome caiu e a comida deixou de existir
    assert world.get(agent, Needs).hunger < 0.7
    assert list(Query(world).all(Food)) == []
