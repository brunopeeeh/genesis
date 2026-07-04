# genesis/resources/space.py

from genesis.ecs.resource import Resource


class Grid2D(Resource):
    """
    O espaço é apenas um Resource.

    Nenhum sistema cognitivo conhece a implementação do espaço —
    amanhã pode existir hex, navegação contínua ou regiões sem
    alterar o cérebro. Umidade e fertilidade vivem no terreno,
    não nos agentes: o mundo tem estado próprio.
    """

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.moisture = [0.0] * (width * height)
        self.fertility = [0.2] * (width * height)
        # índice espacial: cache derivado, não é estado da simulação
        # (o prefixo _ o mantém fora do snapshot/hash)
        self._buckets = {}

    # -------------------- geometria

    def index(self, x, y):
        return y * self.width + x

    def in_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def clamp(self, x, y):
        x = max(0, min(self.width - 1, x))
        y = max(0, min(self.height - 1, y))
        return x, y

    @staticmethod
    def manhattan(x1, y1, x2, y2):
        return abs(x1 - x2) + abs(y1 - y2)

    @staticmethod
    def chebyshev(x1, y1, x2, y2):
        return max(abs(x1 - x2), abs(y1 - y2))

    def step_toward(self, x, y, tx, ty):
        """
        Um passo determinístico em direção ao alvo.
        Prefere o eixo com maior distância; empate resolve em x.
        """
        dx = tx - x
        dy = ty - y
        if dx == 0 and dy == 0:
            return x, y
        if abs(dx) >= abs(dy):
            return x + (1 if dx > 0 else -1), y
        return x, y + (1 if dy > 0 else -1)

    # -------------------- índice espacial (bucket por célula)

    def rebuild_index(self, positions):
        """
        Reconstrói o índice a partir do store {entity_id: Position}.
        É um cache derivado: quem consulta vizinhança paga O(raio²)
        em vez de varrer todas as entidades do mundo.
        """
        buckets = {}
        for eid, position in positions.items():
            buckets.setdefault(self.index(position.x, position.y), []).append(eid)
        self._buckets = buckets

    def entities_within(self, x, y, radius):
        """
        Ids das entidades indexadas a distância Chebyshev <= radius,
        em ordem crescente de id — requisito de determinismo.
        """
        found = []
        for cy in range(max(0, y - radius), min(self.height - 1, y + radius) + 1):
            row = cy * self.width
            for cx in range(max(0, x - radius), min(self.width - 1, x + radius) + 1):
                bucket = self._buckets.get(row + cx)
                if bucket:
                    found.extend(bucket)
        found.sort()
        return found

    # -------------------- terreno

    def moisture_at(self, x, y):
        return self.moisture[self.index(x, y)]

    def add_moisture(self, x, y, amount):
        i = self.index(x, y)
        self.moisture[i] = min(1.0, self.moisture[i] + amount)

    def rain_all(self, amount):
        self.moisture = [min(1.0, m + amount) for m in self.moisture]

    def evaporate(self, factor):
        """A água continua evaporando — sempre, com ou sem agentes."""
        self.moisture = [m * factor for m in self.moisture]

    def fertility_at(self, x, y):
        return self.fertility[self.index(x, y)]

    def add_fertility(self, x, y, amount):
        i = self.index(x, y)
        self.fertility[i] = min(1.0, self.fertility[i] + amount)

    def consume_fertility(self, x, y, amount):
        i = self.index(x, y)
        self.fertility[i] = max(0.0, self.fertility[i] - amount)

    def move_cost(self, x, y):
        """Chuva → lama → movimento mais caro. O planner não sabe disso."""
        return 1.0 + self.moisture_at(x, y)
