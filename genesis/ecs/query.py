# genesis/ecs/query.py


class Query:
    """
    Consulta entidades que possuem TODOS os componentes pedidos.

    A iteração é sempre em ordem crescente de entity_id — requisito
    de determinismo: a mesma seed deve produzir a mesma história.
    """

    def __init__(self, world):
        self.world = world

    def all(self, *component_types):
        if not component_types:
            return

        stores = [self.world.get_component(c) for c in component_types]

        ids = set(stores[0].keys())
        for store in stores[1:]:
            ids &= store.keys()

        for eid in sorted(ids):
            yield (eid, *(store[eid] for store in stores))

    def first(self, *component_types):
        for row in self.all(*component_types):
            return row
        return None
