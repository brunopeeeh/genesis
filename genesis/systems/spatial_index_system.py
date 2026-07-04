# genesis/systems/spatial_index_system.py

from genesis.components.position import Position
from genesis.ecs.system import System
from genesis.resources.space import Grid2D


class SpatialIndexSystem(System):
    """
    Reconstrói o índice espacial do Grid2D antes da percepção.

    O índice é um cache derivado das Positions — não é estado da
    simulação (fica fora do hash) e nenhum sistema cognitivo sabe
    que ele existe: PerceptionSystem e ReflectionSystem apenas
    perguntam "quem está perto?" ao espaço, como sempre fizeram
    conceitualmente. Composição, não modificação.
    """

    def update(self, world):
        grid = world.get_resource(Grid2D)
        grid.rebuild_index(world.get_component(Position))
