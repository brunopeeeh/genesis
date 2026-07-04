# genesis/components/diet.py

from dataclasses import dataclass
from typing import Tuple

from genesis.ecs.component import Component


@dataclass
class Diet(Component):
    """
    O que este agente come — dados puros, jamais ifs de espécie.

    food_kinds: espécies de entidades Food que ele colhe/come
                (humano: "fruit"; lobo: "corpse" — carniça).
    prey:       espécies que ele caça. Caçar é apenas o planner de
                "eat" quando não há comida lembrada mas há presa.
    damage:     dano por ataque ao caçar.

    A relação predador↔presa emerge na percepção: quem está na minha
    dieta vira memória "prey_seen"; quem me tem na dieta dele vira
    "threat_seen". Nenhum sistema conhece lobos ou humanos.
    """

    food_kinds: Tuple[str, ...] = ()
    prey: Tuple[str, ...] = ()
    damage: float = 0.35
