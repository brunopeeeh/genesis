# genesis/simulation/builder.py

"""
Montagem do mundo. A ordem dos sistemas é o pipeline canônico:

  tempo → clima → ciclos → ecologia → fisiologia →
  percepção → planejamento → ação → movimento →
  envelhecimento → reprodução → memória → reflexão →
  emoção → morte → snapshot

Física primeiro, cognição no meio, consequências no fim.
"""

from genesis import ENGINE_VERSION
from genesis.components.belief import Beliefs
from genesis.components.body import Body
from genesis.components.brain import Brain
from genesis.components.culture import Culture
from genesis.components.diet import Diet
from genesis.components.emotion import Emotion
from genesis.components.genetics import random_genome
from genesis.components.identity import Identity
from genesis.components.inventory import Inventory
from genesis.components.lifecycle import Lifecycle
from genesis.components.memory import MemoryStore
from genesis.components.needs import Needs
from genesis.components.position import Position
from genesis.components.species import Species
from genesis.components.vision import Vision
from genesis.ecs.world import World
from genesis.events.bus import EventBus
from genesis.events.causal import CausalGraph
from genesis.events.history import EventHistory
from genesis.observability.manifest import Manifest
from genesis.observability.snapshot import SnapshotStore, SnapshotSystem
from genesis.resources.clock import Clock
from genesis.resources.configuration import SimulationConfig
from genesis.resources.random import RandomSource
from genesis.resources.space import Grid2D
from genesis.resources.stats import Stats
from genesis.resources.weather import Weather
from genesis.simulation.simulation import Simulation
from genesis.systems.action_system import ActionSystem
from genesis.systems.aging_system import AgingSystem
from genesis.systems.clock_system import ClockSystem
from genesis.systems.death_system import DeathSystem
from genesis.systems.emotion_system import EmotionSystem
from genesis.systems.fauna_system import FaunaSystem
from genesis.systems.flora_system import FloraSystem, tree_stages
from genesis.systems.lifecycle_system import LifecycleSystem
from genesis.systems.memory_system import MemorySystem
from genesis.systems.movement_system import MovementSystem
from genesis.systems.needs_system import NeedsSystem
from genesis.systems.perception_system import PerceptionSystem
from genesis.systems.planning_system import PlanningSystem
from genesis.systems.reflection_system import ReflectionSystem
from genesis.systems.reproduction_system import NAMES, ReproductionSystem
from genesis.systems.spatial_index_system import SpatialIndexSystem
from genesis.systems.weather_system import WeatherSystem


def build_world(config):
    world = World()

    rng = RandomSource(config.seed)
    history = EventHistory() if config.record_history else None
    causal = CausalGraph() if config.record_causality else None

    bus = EventBus(history=history, causal=causal)
    clock = Clock()
    bus.attach_clock(clock)

    world.add_resource(config)
    world.add_resource(clock)
    world.add_resource(rng)
    world.add_resource(bus)
    if history is not None:
        world.add_resource(history)
    if causal is not None:
        world.add_resource(causal)
    world.add_resource(Grid2D(config.world_width, config.world_height))
    world.add_resource(Weather())
    world.add_resource(Stats())
    world.add_resource(SnapshotStore())
    world.add_resource(Manifest(
        engine_version=ENGINE_VERSION,
        profile=config.profile,
        seed=config.seed,
        world_width=config.world_width,
        world_height=config.world_height,
        initial_agents=config.initial_agents,
        initial_wolves=config.initial_wolves,
        initial_trees=config.initial_trees,
    ))

    _spawn_trees(world, config, rng)
    _spawn_agents(world, config, rng)
    _spawn_wolves(world, config, rng)
    return world


def _spawn_trees(world, config, rng):
    for _ in range(config.initial_trees):
        x = rng.randint(0, config.world_width - 1)
        y = rng.randint(0, config.world_height - 1)
        lifecycle = Lifecycle(stages=tree_stages())
        # começa em fase aleatória para dessincronizar a floresta
        lifecycle.index = rng.randint(0, 4)
        lifecycle.timer = rng.randint(0, lifecycle.current.duration - 1)
        world.create_entity(Position(x, y), Species("tree"), lifecycle)


def _spawn_creature(world, config, rng, name, species, diet, hunger_rate=0.0035):
    genome = random_genome(rng)
    x = rng.randint(0, config.world_width - 1)
    y = rng.randint(0, config.world_height - 1)
    world.create_entity(
        Position(x, y),
        Body(
            age=rng.randint(1200, 2400),
            mature_age=1200,
            lifespan=rng.randint(6000, 9000),
            speed=genome.get("speed"),
        ),
        Needs(
            hunger=round(rng.uniform(0.1, 0.4), 3),
            energy=round(rng.uniform(0.7, 1.0), 3),
            hunger_rate=hunger_rate,
        ),
        Vision(radius=int(genome.get("vision", 6))),
        MemoryStore(),
        Emotion(),
        Beliefs(),
        Culture(),
        Identity(name=name, generation=1),
        Inventory(),
        genome,
        Brain(),
        Species(species),
        diet,
    )


def _spawn_agents(world, config, rng):
    for i in range(config.initial_agents):
        _spawn_creature(
            world, config, rng,
            name=NAMES[i % len(NAMES)],
            species="human",
            diet=Diet(food_kinds=("fruit",)),
        )


def _spawn_wolves(world, config, rng):
    for i in range(config.initial_wolves):
        _spawn_creature(
            world, config, rng,
            name=f"Lobo-{i + 1}",
            species="wolf",
            diet=Diet(food_kinds=("corpse",), prey=("human",), damage=0.35),
            # metabolismo de carnívoro: refeições grandes e raras
            hunger_rate=0.002,
        )


def build_simulation(config=None):
    config = config or SimulationConfig.micro()
    world = build_world(config)
    simulation = Simulation(world)

    simulation.add_system(ClockSystem())
    simulation.add_system(WeatherSystem())
    simulation.add_system(LifecycleSystem())
    simulation.add_system(FloraSystem())
    simulation.add_system(FaunaSystem())
    simulation.add_system(NeedsSystem())
    simulation.add_system(SpatialIndexSystem())
    simulation.add_system(PerceptionSystem())
    simulation.add_system(PlanningSystem())
    simulation.add_system(ActionSystem())
    simulation.add_system(MovementSystem())
    simulation.add_system(AgingSystem())
    simulation.add_system(ReproductionSystem())
    simulation.add_system(MemorySystem())
    simulation.add_system(ReflectionSystem())
    simulation.add_system(EmotionSystem())
    simulation.add_system(DeathSystem())
    if config.snapshot_every > 0:
        simulation.add_system(SnapshotSystem(interval=config.snapshot_every))

    return simulation
