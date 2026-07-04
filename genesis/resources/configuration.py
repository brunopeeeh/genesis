# genesis/resources/configuration.py

from dataclasses import dataclass

from genesis.ecs.resource import Resource


@dataclass
class SimulationConfig(Resource):
    """
    Configuração de uma execução.

    O Genesis opera em três escalas:
      micro  — 5 agentes, observabilidade total (debug, replay)
      medium — centenas de agentes, ecossistema
      macro  — milhares, headless: sem história, sem causalidade,
               sem snapshots. Somente evolução.
    """

    profile: str = "micro"
    seed: int = 42
    world_width: int = 24
    world_height: int = 24
    initial_agents: int = 5
    initial_wolves: int = 1
    initial_trees: int = 10
    max_population: int = 40

    # observabilidade (a simulação NÃO depende de nenhum destes)
    record_history: bool = True
    record_causality: bool = True
    snapshot_every: int = 100  # 0 = desligado

    @classmethod
    def micro(cls, seed=42):
        return cls(profile="micro", seed=seed)

    @classmethod
    def medium(cls, seed=42):
        return cls(
            profile="medium",
            seed=seed,
            world_width=64,
            world_height=64,
            initial_agents=300,
            initial_wolves=6,
            initial_trees=320,
            max_population=900,
            record_causality=False,
            snapshot_every=200,
        )

    @classmethod
    def macro(cls, seed=42):
        return cls(
            profile="macro",
            seed=seed,
            world_width=160,
            world_height=160,
            initial_agents=2000,
            initial_wolves=100,
            initial_trees=1500,
            max_population=8000,
            record_history=False,
            record_causality=False,
            snapshot_every=0,
        )
