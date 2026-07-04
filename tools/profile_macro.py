# tools/profile_macro.py
#
# Onde o tempo é gasto? Roda o perfil macro em escala arbitrária sob
# cProfile e imprime os hotspots — o mapa para a próxima otimização.
#
#   py tools/profile_macro.py --agents 10000 --ticks 100

import argparse
import cProfile
import pstats
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from genesis.components.body import Body
from genesis.components.brain import Brain
from genesis.components.food import Food
from genesis.ecs.query import Query
from genesis.resources.configuration import SimulationConfig
from genesis.simulation.builder import build_simulation


def main():
    parser = argparse.ArgumentParser(description="Profiler do perfil macro")
    parser.add_argument("--agents", type=int, default=10000)
    parser.add_argument("--trees", type=int, default=None,
                        help="padrão: 75%% dos agentes, como no macro")
    parser.add_argument("--size", type=int, default=None,
                        help="lado do mundo; padrão mantém a densidade do macro")
    parser.add_argument("--ticks", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--top", type=int, default=20)
    args = parser.parse_args()

    # macro canônico: 2000 agentes em 160x160 → ~0.078 agentes/célula
    size = args.size or max(160, int((args.agents / 0.078125) ** 0.5))
    trees = args.trees if args.trees is not None else int(args.agents * 0.75)

    config = SimulationConfig(
        profile="macro",
        seed=args.seed,
        world_width=size,
        world_height=size,
        initial_agents=args.agents,
        initial_trees=trees,
        max_population=args.agents * 3,
        record_history=False,
        record_causality=False,
        snapshot_every=0,
    )

    print(f"profiling | agents={args.agents} trees={trees} "
          f"world={size}x{size} ticks={args.ticks} seed={args.seed}")

    simulation = build_simulation(config)

    profiler = cProfile.Profile()
    started = time.perf_counter()
    profiler.enable()
    simulation.run(args.ticks)
    profiler.disable()
    elapsed = time.perf_counter() - started

    query = Query(simulation.world)
    agents = sum(1 for _ in query.all(Body, Brain))
    foods = sum(1 for _ in query.all(Food))
    print(f"\n{args.ticks} ticks em {elapsed:.1f}s "
          f"({args.ticks / max(elapsed, 1e-9):.2f} ticks/s) | "
          f"agentes vivos {agents} | comida {foods}\n")

    print("=" * 30, "por tempo próprio (tottime)", "=" * 30)
    stats = pstats.Stats(profiler)
    stats.sort_stats("tottime").print_stats(args.top)

    print("=" * 30, "por sistema (cumulative)", "=" * 30)
    stats.sort_stats("cumulative").print_stats(r"_system\.py.*update|executor|command")


if __name__ == "__main__":
    main()
