# genesis/components/species.py

from dataclasses import dataclass

from genesis.ecs.component import Component


@dataclass
class Species(Component):
    """Rótulo taxonômico: 'tree', 'fruit', 'corpse', 'human'..."""

    kind: str = ""
