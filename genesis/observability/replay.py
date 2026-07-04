# genesis/observability/replay.py

"""
Replay por reconstrução: como toda aleatoriedade vem da seed e toda
iteração é ordenada, reexecutar com o mesmo Manifest reproduz a
história exata — evento por evento, tick por tick.
"""

from .snapshot import state_hash


def run_simulation(config, ticks):
    """Constrói e roda uma simulação completa. Retorna (simulation, hash)."""
    from genesis.simulation.builder import build_simulation

    simulation = build_simulation(config)
    simulation.run(ticks)
    return simulation, state_hash(simulation.world)


def replay_from_manifest(manifest, ticks):
    """Reconstrói a execução descrita por um Manifest."""
    from genesis.resources.configuration import SimulationConfig

    factory = getattr(SimulationConfig, manifest.profile)
    config = factory(seed=manifest.seed)
    return run_simulation(config, ticks)


def verify_determinism(config_factory, ticks, seed=42):
    """Roda duas vezes com a mesma seed e compara os hashes finais."""
    _, hash_a = run_simulation(config_factory(seed=seed), ticks)
    _, hash_b = run_simulation(config_factory(seed=seed), ticks)
    return hash_a == hash_b, hash_a, hash_b
