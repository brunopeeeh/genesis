# tests/test_determinism.py

"""
O contrato mais importante do Genesis: mesma seed = mesma história.
Sem isso não existe replay, não existe causalidade, não existe evolução
comparável.
"""

from genesis.observability.replay import run_simulation, verify_determinism
from genesis.resources.configuration import SimulationConfig


def test_same_seed_same_history():
    ok, hash_a, hash_b = verify_determinism(
        SimulationConfig.micro, ticks=600, seed=42
    )
    assert ok, f"execuções divergiram: {hash_a} != {hash_b}"


def test_different_seeds_different_histories():
    _, hash_a = run_simulation(SimulationConfig.micro(seed=1), ticks=600)
    _, hash_b = run_simulation(SimulationConfig.micro(seed=2), ticks=600)
    assert hash_a != hash_b


def test_replay_from_manifest_reproduces_the_run():
    from genesis.observability.manifest import Manifest
    from genesis.observability.replay import replay_from_manifest

    simulation, original_hash = run_simulation(
        SimulationConfig.micro(seed=7), ticks=400
    )
    manifest = simulation.world.get_resource(Manifest)

    _, replayed_hash = replay_from_manifest(manifest, ticks=400)
    assert replayed_hash == original_hash


def test_headless_macro_profile_runs_without_observability():
    config = SimulationConfig.macro(seed=3)
    config.initial_agents = 50   # versão reduzida para o teste ser rápido
    config.initial_trees = 40
    config.world_width = 32
    config.world_height = 32

    simulation, final_hash = run_simulation(config, ticks=300)

    from genesis.events.bus import EventBus
    from genesis.events.causal import CausalGraph
    from genesis.events.history import EventHistory

    world = simulation.world
    assert world.get_resource(EventBus).history is None
    assert world.try_resource(EventHistory) is None
    assert world.try_resource(CausalGraph) is None
    assert len(final_hash) == 64
