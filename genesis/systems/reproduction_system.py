# genesis/systems/reproduction_system.py

import dataclasses

from genesis.components.belief import Beliefs
from genesis.components.body import Body
from genesis.components.brain import Brain
from genesis.components.culture import Culture
from genesis.components.diet import Diet
from genesis.components.emotion import Emotion
from genesis.components.genetics import Genome, mix_genomes
from genesis.components.identity import Identity
from genesis.components.inventory import Inventory
from genesis.components.memory import MemoryStore
from genesis.components.needs import Needs
from genesis.components.position import Position
from genesis.components.species import Species
from genesis.components.vision import Vision
from genesis.ecs.query import Query
from genesis.ecs.system import System
from genesis.events.bus import EventBus
from genesis.events.domain import ChildBorn
from genesis.resources.configuration import SimulationConfig
from genesis.resources.random import RandomSource
from genesis.resources.space import Grid2D
from genesis.resources.stats import Stats

NAMES = [
    "Ada", "Bento", "Cora", "Davi", "Elis", "Fabio", "Gaia", "Hugo",
    "Iris", "Joca", "Kaya", "Luan", "Mira", "Nilo", "Olga", "Pedro",
    "Quiti", "Rosa", "Selo", "Tale", "Una", "Vito", "Wana", "Ximo",
]


class ReproductionSystem(System):
    """
    Adultos saudáveis, alimentados e adjacentes podem gerar um filho.
    O genoma do filho mistura os pais com mutação — daqui vem a
    evolução. Cooldown evita explosão populacional.
    """

    COOLDOWN = 1000

    def update(self, world):
        config = world.get_resource(SimulationConfig)
        adults = {
            eid: body
            for eid, body, needs, _ in Query(world).all(Body, Needs, Position)
            if body.age >= body.mature_age
            and body.fertility_cooldown == 0
            and body.health > 0.6
            and needs.hunger < 0.5
            and needs.energy > 0.4
        }

        population = sum(1 for _ in Query(world).all(Body, Brain))
        if population >= config.max_population:
            return

        # o índice da percepção está defasado (houve movimento);
        # reconstruir custa O(N) — o pareamento vira O(A) em vez de O(A²)
        grid = world.get_resource(Grid2D)
        grid.rebuild_index(world.get_component(Position))
        positions = world.get_component(Position)

        species = world.get_component(Species)

        def kind_of(eid):
            return species[eid].kind if eid in species else ""

        # parceiro escolhido: o menor id adjacente maior que o próprio,
        # da mesma espécie — lobos geram lobos, humanos geram humanos
        paired = set()
        for eid_a, body_a in adults.items():
            if eid_a in paired:
                continue
            pos_a = positions[eid_a]
            for eid_b in grid.entities_within(pos_a.x, pos_a.y, 1):
                if eid_b <= eid_a or eid_b in paired or eid_b not in adults:
                    continue
                if kind_of(eid_b) != kind_of(eid_a):
                    continue
                self._birth(world, eid_a, eid_b, pos_a)
                body_a.fertility_cooldown = self.COOLDOWN
                adults[eid_b].fertility_cooldown = self.COOLDOWN
                paired.add(eid_a)
                paired.add(eid_b)
                break

    def _birth(self, world, parent_a, parent_b, position):
        rng = world.get_resource(RandomSource)
        grid = world.get_resource(Grid2D)

        genome_a = world.get(parent_a, Genome)
        genome_b = world.get(parent_b, Genome)
        genome = mix_genomes(genome_a, genome_b, rng)

        identity_a = world.get(parent_a, Identity)
        identity_b = world.get(parent_b, Identity)
        generation = max(
            identity_a.generation if identity_a else 1,
            identity_b.generation if identity_b else 1,
        ) + 1

        x, y = grid.clamp(position.x + rng.randint(-1, 1),
                          position.y + rng.randint(-1, 1))

        parent_needs = world.get(parent_a, Needs)
        hunger_rate = parent_needs.hunger_rate if parent_needs else 0.0035

        components = [
            Position(x, y),
            Body(
                age=0,
                mature_age=1200,
                lifespan=rng.randint(6000, 9000),
                speed=genome.get("speed"),
            ),
            Needs(hunger=0.3, energy=0.9, hunger_rate=hunger_rate),
            Vision(radius=int(genome.get("vision", 6))),
            MemoryStore(),
            Emotion(),
            Beliefs(),
            Culture(),
            Identity(
                name=rng.choice(NAMES),
                generation=generation,
                parent_ids=(parent_a, parent_b),
            ),
            Inventory(),
            genome,
            Brain(),
        ]

        # o filho herda espécie e dieta dos pais (pais pareiam apenas
        # dentro da mesma espécie, então o pai A basta)
        parent_species = world.get(parent_a, Species)
        if parent_species is not None:
            components.append(Species(parent_species.kind))
        parent_diet = world.get(parent_a, Diet)
        if parent_diet is not None:
            components.append(dataclasses.replace(parent_diet))

        child = world.create_entity(*components)

        stats = world.try_resource(Stats)
        if stats is not None:
            stats.births += 1

        bus = world.try_resource(EventBus)
        if bus is not None:
            bus.publish(ChildBorn(
                child_id=child.id,
                parent_ids=(parent_a, parent_b),
                generation=generation,
                x=x, y=y,
            ))
