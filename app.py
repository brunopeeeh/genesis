# app.py — CLI do Genesis
#
#   py app.py --profile micro  --ticks 3000
#   py app.py --profile medium --ticks 2000
#   py app.py --profile macro  --ticks 500   (headless: só evolução)

import argparse
import time

from genesis.components.food import Food
from genesis.components.species import Species
from genesis.ecs.query import Query
from genesis.events.history import EventHistory
from genesis.observability.snapshot import SnapshotStore, state_hash
from genesis.resources.clock import Clock
from genesis.resources.configuration import SimulationConfig
from genesis.resources.stats import Stats
from genesis.simulation.builder import build_simulation


def census(world):
    query = Query(world)
    humans = wolves = trees = 0
    for _, species in query.all(Species):
        if species.kind == "human":
            humans += 1
        elif species.kind == "wolf":
            wolves += 1
        elif species.kind == "tree":
            trees += 1
    foods = sum(1 for _ in query.all(Food))
    return humans, wolves, trees, foods


def main():
    parser = argparse.ArgumentParser(description="Genesis simulation engine")
    parser.add_argument("--profile", choices=["micro", "medium", "macro"],
                        default="micro")
    parser.add_argument("--ticks", type=int, default=3000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--report-every", type=int, default=500)
    args = parser.parse_args()

    config = getattr(SimulationConfig, args.profile)(seed=args.seed)
    simulation = build_simulation(config)
    world = simulation.world

    print(f"Genesis | profile={config.profile} seed={config.seed} "
          f"world={config.world_width}x{config.world_height} "
          f"agents={config.initial_agents}")

    started = time.perf_counter()
    for block_start in range(0, args.ticks, args.report_every):
        block = min(args.report_every, args.ticks - block_start)
        simulation.run(block)
        clock = world.get_resource(Clock)
        humans, wolves, trees, foods = census(world)
        print(f"  tick {clock.tick:>6} (dia {clock.day:>3}, ano {clock.year}) | "
              f"humanos {humans:>5} | lobos {wolves:>4} | "
              f"árvores {trees:>5} | comida {foods:>5}")
    elapsed = time.perf_counter() - started

    stats = world.get_resource(Stats)
    print(f"\n{args.ticks} ticks em {elapsed:.1f}s "
          f"({args.ticks / max(elapsed, 1e-9):,.0f} ticks/s)")
    print(f"nascimentos {stats.births} | mortes {stats.deaths} "
          f"(fome {stats.deaths_by_starvation}, velhice {stats.deaths_by_old_age}, "
          f"violência {stats.deaths_by_violence}) | "
          f"refeições {stats.meals}")

    history = world.try_resource(EventHistory)
    if history is not None:
        print(f"eventos registrados: {history.count()}")

    store = world.try_resource(SnapshotStore)
    if store is not None and store.snapshots:
        print(f"snapshots: {len(store.snapshots)} "
              f"(último no tick {store.latest()['tick']})")

    print(f"hash final: {state_hash(world)}")


if __name__ == "__main__":
    main()
