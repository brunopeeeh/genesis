# examples/example_replay.py
#
# O contrato de replay: qualquer execução é reproduzível a partir
# do seu Manifest. Mesma seed + mesma config = mesmo hash final.

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# console Windows usa cp1252 por padrão e engasga no ✔ do veredito
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from genesis.observability.manifest import Manifest
from genesis.observability.replay import replay_from_manifest, run_simulation
from genesis.resources.configuration import SimulationConfig


def main():
    print("Executando o mundo original (seed 7, 800 ticks)...")
    simulation, original_hash = run_simulation(
        SimulationConfig.micro(seed=7), ticks=800
    )
    manifest = simulation.world.get_resource(Manifest)
    print(f"  manifest: {manifest.to_dict()}")
    print(f"  hash:     {original_hash}\n")

    print("Reconstruindo a partir do Manifest...")
    _, replayed_hash = replay_from_manifest(manifest, ticks=800)
    print(f"  hash:     {replayed_hash}\n")

    if original_hash == replayed_hash:
        print("✔ histórias idênticas — o passado é reproduzível.")
    else:
        print("✘ DIVERGÊNCIA — o contrato de determinismo foi quebrado!")


if __name__ == "__main__":
    main()
