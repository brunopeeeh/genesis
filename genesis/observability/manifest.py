# genesis/observability/manifest.py

from dataclasses import asdict, dataclass

from genesis.ecs.resource import Resource


@dataclass
class Manifest(Resource):
    """
    Certidão de nascimento de uma execução: tudo que é preciso para
    reproduzi-la exatamente. Seed + config + versão = mesma história.
    """

    engine_version: str = ""
    profile: str = ""
    seed: int = 0
    world_width: int = 0
    world_height: int = 0
    initial_agents: int = 0
    initial_wolves: int = 0
    initial_trees: int = 0

    def to_dict(self):
        return asdict(self)
