# genesis/components/needs.py

from dataclasses import dataclass

from genesis.ecs.component import Component


@dataclass
class Needs(Component):
    """
    Necessidades fisiológicas.
    hunger: 0 = saciado, 1 = morrendo de fome.
    energy: 1 = descansado, 0 = exausto.
    """

    hunger: float = 0.2
    energy: float = 0.9
    hunger_rate: float = 0.0035
    energy_rate: float = 0.0018
    asleep: bool = False

    # flags de disparo único para NeedBecameCritical
    hunger_critical: bool = False
    energy_critical: bool = False
