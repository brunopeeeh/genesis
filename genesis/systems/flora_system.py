# genesis/systems/flora_system.py

from genesis.components.food import Food
from genesis.components.lifecycle import Lifecycle, Stage
from genesis.components.position import Position
from genesis.components.species import Species
from genesis.ecs.query import Query
from genesis.ecs.system import System
from genesis.events.bus import EventBus
from genesis.events.domain import LifecycleAdvanced, LifecycleCompleted
from genesis.resources.random import RandomSource
from genesis.resources.space import Grid2D
from genesis.resources.stats import Stats


def tree_stages():
    """seed → sapling → mature ⇄ fruiting (3x) → decaying → soil."""
    return [
        Stage("seed", 150),
        Stage("sapling", 350),
        Stage("mature", 400),
        Stage("fruiting", 150),
        Stage("mature", 400),
        Stage("fruiting", 150),
        Stage("mature", 400),
        Stage("fruiting", 150),
        Stage("decaying", 250),
        Stage("soil", 150),
    ]


def fruit_stages():
    return [Stage("fresh", 400), Stage("rotting", 200)]


def corpse_stages():
    return [Stage("decaying", 250), Stage("bones", 400), Stage("soil", 100)]


class FloraSystem(System):
    """
    Reage aos eventos de ciclo dando-lhes significado ecológico:

      fruiting → nascem frutos          (Árvore → Fruto)
      soil     → o solo fica fértil     (Podridão → Composto)
      ciclo da árvore completo → nova semente (Solo fértil → Nova árvore)

    Nada aqui altera o Planner, o A* ou a Utility.
    """

    def __init__(self):
        self.world = None

    def register(self, world):
        self.world = world
        bus = world.try_resource(EventBus)
        if bus is not None:
            bus.subscribe(LifecycleAdvanced, self.on_stage)
            bus.subscribe(LifecycleCompleted, self.on_completed)

    # -------------------- reações a eventos

    def on_stage(self, event):
        world = self.world
        if event.stage == "fruiting" and event.species == "tree":
            self._spawn_fruits(event)
        elif event.stage == "soil":
            position = world.get(event.entity_id, Position)
            if position is not None:
                grid = world.get_resource(Grid2D)
                grid.add_fertility(position.x, position.y, 0.5)

    def on_completed(self, event):
        if event.species == "tree":
            self._spawn_seed(event.x, event.y, cause=event)

    # -------------------- ecologia

    def _spawn_fruits(self, event):
        world = self.world
        position = world.get(event.entity_id, Position)
        if position is None:
            return
        grid = world.get_resource(Grid2D)
        rng = world.get_resource(RandomSource)
        bus = world.try_resource(EventBus)

        count = rng.randint(1, 3)
        for _ in range(count):
            fx, fy = grid.clamp(
                position.x + rng.randint(-1, 1),
                position.y + rng.randint(-1, 1),
            )
            world.create_entity(
                Position(fx, fy),
                Food(nutrition=0.35),
                Species("fruit"),
                Lifecycle(stages=fruit_stages()),
            )

    def _spawn_seed(self, x, y, cause=None):
        world = self.world
        grid = world.get_resource(Grid2D)
        rng = world.get_resource(RandomSource)

        sx, sy = grid.clamp(x + rng.randint(-2, 2), y + rng.randint(-2, 2))
        if not rng.chance(0.3 + grid.fertility_at(sx, sy) * 0.7):
            return

        grid.consume_fertility(sx, sy, 0.3)
        world.create_entity(
            Position(sx, sy),
            Species("tree"),
            Lifecycle(stages=tree_stages()),
        )
        stats = world.try_resource(Stats)
        if stats is not None:
            stats.trees_sprouted += 1

    # -------------------- por tick: umidade acelera crescimento

    def update(self, world):
        if self.world is None:
            self.world = world
        grid = world.get_resource(Grid2D)

        for eid, lifecycle, species, position in Query(world).all(
            Lifecycle, Species, Position
        ):
            if species.kind != "tree":
                continue
            if lifecycle.current.name in ("seed", "sapling"):
                if grid.moisture_at(position.x, position.y) > 0.3:
                    lifecycle.timer += 1  # chuva → cresce mais rápido
