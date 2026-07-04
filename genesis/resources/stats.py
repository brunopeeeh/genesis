# genesis/resources/stats.py

from dataclasses import dataclass

from genesis.ecs.resource import Resource


@dataclass
class Stats(Resource):
    """
    Contadores agregados baratos — funcionam até no perfil macro,
    onde história e causalidade estão desligadas.
    """

    births: int = 0
    deaths: int = 0
    deaths_by_starvation: int = 0
    deaths_by_old_age: int = 0
    deaths_by_violence: int = 0
    meals: int = 0
    trees_sprouted: int = 0
