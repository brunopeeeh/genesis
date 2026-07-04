# tests/test_predation.py
#
# Predação por composição: nenhum sistema conhece "lobo" ou "humano" —
# a relação predador↔presa emerge do componente Diet (dados puros).

from genesis.components.belief import Beliefs
from genesis.components.body import Body
from genesis.components.brain import Brain
from genesis.components.diet import Diet
from genesis.components.food import Food
from genesis.components.memory import MemoryStore
from genesis.components.needs import Needs
from genesis.components.position import Position
from genesis.components.species import Species
from genesis.components.vision import Vision
from genesis.ecs.world import World
from genesis.resources.clock import Clock
from genesis.resources.random import RandomSource
from genesis.resources.space import Grid2D
from genesis.systems.death_system import DeathSystem
from genesis.systems.perception_system import PerceptionSystem
from genesis.systems.planning_system import PlanningSystem
from genesis.systems.reproduction_system import ReproductionSystem
from genesis.systems.spatial_index_system import SpatialIndexSystem

WOLF_DIET = Diet(food_kinds=("corpse",), prey=("human",), damage=0.35)
HUMAN_DIET = Diet(food_kinds=("fruit",))


def make_world():
    world = World()
    world.add_resource(Clock())
    world.add_resource(Grid2D(20, 20))
    world.add_resource(RandomSource(7))
    return world


def make_wolf(world, x, y, **needs):
    return world.create_entity(
        Position(x, y), Vision(radius=6), MemoryStore(), Needs(**needs),
        Body(), Brain(), Species("wolf"), WOLF_DIET,
    )


def make_human(world, x, y, **needs):
    return world.create_entity(
        Position(x, y), Vision(radius=6), MemoryStore(), Needs(**needs),
        Body(), Brain(), Species("human"), HUMAN_DIET,
    )


def perceive(world):
    SpatialIndexSystem().update(world)
    PerceptionSystem().update(world)


# -------------------- percepção


def test_wolf_sees_human_as_prey_and_human_sees_wolf_as_threat():
    world = make_world()
    wolf = make_wolf(world, 5, 5)
    human = make_human(world, 7, 6)

    perceive(world)

    wolf_memory = world.get(wolf, MemoryStore)
    prey = wolf_memory.of_kind("prey_seen")
    assert len(prey) == 1 and prey[0].subject_id == human.id

    human_memory = world.get(human, MemoryStore)
    threats = human_memory.of_kind("threat_seen")
    assert len(threats) == 1 and threats[0].subject_id == wolf.id
    # lobo não teme humano, humano não é presa de humano
    assert wolf_memory.of_kind("threat_seen") == []
    assert human_memory.of_kind("prey_seen") == []


def test_diet_filters_food_memories():
    world = make_world()
    wolf = make_wolf(world, 5, 5)
    human = make_human(world, 6, 6)
    world.create_entity(Position(5, 6), Food(), Species("fruit"))
    world.create_entity(Position(6, 5), Food(nutrition=0.6), Species("corpse"))

    perceive(world)

    wolf_food = world.get(wolf, MemoryStore).of_kind("food_seen")
    human_food = world.get(human, MemoryStore).of_kind("food_seen")
    assert [m.x for m in wolf_food] == [6]      # só a carniça
    assert [m.x for m in human_food] == [5]     # só a fruta


# -------------------- cérebro


def test_hungry_wolf_without_carrion_plans_hunt():
    world = make_world()
    wolf = make_wolf(world, 5, 5, hunger=0.8)
    make_human(world, 8, 8)

    perceive(world)
    PlanningSystem().update(world)

    brain = world.get(wolf, Brain)
    assert brain.goal == "hunt"
    # o plano termina em ataque
    assert type(brain.plan[-1]).__name__ == "AttackCommand"


def test_threatened_human_flees_away_from_wolf():
    world = make_world()
    human = make_human(world, 10, 10, hunger=0.1)
    make_wolf(world, 12, 10)

    perceive(world)
    PlanningSystem().update(world)

    brain = world.get(human, Brain)
    assert brain.goal == "flee"
    move = brain.plan[0]
    assert move.target_x < 10  # corre para longe do lobo (que está a leste)


def test_fresh_threat_interrupts_current_plan():
    world = make_world()
    human = make_human(world, 10, 10, hunger=0.1)
    brain = world.get(human, Brain)
    brain.goal = "sleep"
    brain.current_command = object()  # ocupado dormindo

    make_wolf(world, 11, 10)
    perceive(world)
    PlanningSystem().update(world)

    assert brain.goal == "flee"
    assert brain.current_command is None


def test_starving_wolf_overrides_fear_is_not_applicable_but_hunger_wins():
    # fome extrema (0.95² ≈ 0.9) vence o medo (0.75): sem paralisia
    world = make_world()
    human = make_human(world, 10, 10, hunger=0.97)
    world.create_entity(Position(10, 11), Food(), Species("fruit"))
    make_wolf(world, 12, 10)

    perceive(world)
    PlanningSystem().update(world)

    assert world.get(human, Brain).goal == "eat"


# -------------------- ciclo: morte vira carniça


def test_death_creates_corpse_with_carrion():
    world = make_world()
    victim = make_human(world, 4, 4)
    world.get(victim, Body).health = 0.0
    world.get(victim, Body).dying_of = "violence"

    DeathSystem().update(world)

    assert not world.entity_exists(victim)
    corpses = [
        (eid, world.get(eid, Food))
        for eid, species in [(e, world.get(e, Species))
                             for e in list(world.entities)]
        if species is not None and species.kind == "corpse"
    ]
    assert len(corpses) == 1
    assert corpses[0][1] is not None and corpses[0][1].nutrition == 0.6


# -------------------- reprodução por espécie


def _make_fertile(world, eid):
    body = world.get(eid, Body)
    body.age = 1300
    body.health = 1.0
    needs = world.get(eid, Needs)
    needs.hunger = 0.1
    needs.energy = 0.9


def test_wolf_and_human_do_not_crossbreed_but_wolves_do():
    from genesis.components.genetics import random_genome
    from genesis.resources.configuration import SimulationConfig
    from genesis.resources.random import RandomSource

    world = make_world()
    world.add_resource(SimulationConfig.micro())
    world.add_resource(RandomSource(1))

    wolf_a = make_wolf(world, 3, 3)
    human = make_human(world, 3, 4)  # adjacente ao lobo
    wolf_b = make_wolf(world, 4, 3)  # adjacente ao lobo A
    for eid in (wolf_a, human, wolf_b):
        _make_fertile(world, eid)
        world.add_component(eid, random_genome(world.get_resource(RandomSource)))

    before = set(world.entities)
    ReproductionSystem().update(world)
    children = set(world.entities) - before

    assert len(children) == 1
    child = children.pop()
    assert world.get(child, Species).kind == "wolf"
    assert world.get(child, Diet).prey == ("human",)
