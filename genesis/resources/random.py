# genesis/resources/random.py

import hashlib
import random as _random

from genesis.ecs.resource import Resource


class RandomSource(Resource):
    """
    Única fonte de aleatoriedade da simulação.

    Regra de determinismo: nenhum sistema pode usar `random`, `time`
    ou qualquer outra fonte externa. Mesma seed = mesma história.
    """

    def __init__(self, seed=42):
        self.seed = seed
        self._rng = _random.Random(seed)

    def uniform(self, a, b):
        return self._rng.uniform(a, b)

    def randint(self, a, b):
        return self._rng.randint(a, b)

    def choice(self, sequence):
        return self._rng.choice(sequence)

    def chance(self, probability):
        return self._rng.random() < probability

    def shuffle(self, items):
        self._rng.shuffle(items)

    def state_signature(self):
        """Assinatura do estado interno — entra no hash do snapshot."""
        raw = repr(self._rng.getstate()).encode()
        return hashlib.sha256(raw).hexdigest()[:16]
