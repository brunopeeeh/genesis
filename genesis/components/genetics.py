# genesis/components/genetics.py

from dataclasses import dataclass, field
from typing import Dict

from genesis.ecs.component import Component

GENE_BOUNDS = {
    "metabolism": (0.7, 1.3),
    "speed": (0.7, 1.3),
    "vision": (3, 9),
    "fertility": (0.7, 1.3),
}


@dataclass
class Genome(Component):
    genes: Dict[str, float] = field(default_factory=dict)

    def get(self, gene, default=1.0):
        return self.genes.get(gene, default)


def random_genome(rng):
    genes = {}
    for gene, (low, high) in sorted(GENE_BOUNDS.items()):
        genes[gene] = round(rng.uniform(low, high), 3)
    return Genome(genes)


def mix_genomes(a, b, rng, mutation_rate=0.05):
    """Herança: média dos pais + mutação ocasional. Evolução real."""
    genes = {}
    for gene, (low, high) in sorted(GENE_BOUNDS.items()):
        value = (a.get(gene) + b.get(gene)) / 2
        if rng.chance(mutation_rate):
            value += rng.uniform(-0.15, 0.15)
        genes[gene] = round(max(low, min(high, value)), 3)
    return Genome(genes)
