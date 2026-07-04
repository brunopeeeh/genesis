# genesis/ecs/world.py

from collections import defaultdict

from .entity import Entity


def _eid(entity):
    """Aceita Entity ou int em qualquer API do World."""
    return entity.id if isinstance(entity, Entity) else entity


class World:
    """
    Contêiner de estado puro: entidades, componentes e recursos.
    Não contém lógica de simulação — isso é papel dos Systems.
    """

    def __init__(self):
        self._next_id = 1
        self.entities = {}
        self.components = defaultdict(dict)
        self.resources = {}

    # -------------------- entidades

    def create_entity(self, *components):
        entity = Entity(self._next_id)
        self.entities[entity.id] = entity
        self._next_id += 1
        for component in components:
            self.add_component(entity, component)
        return entity

    def destroy_entity(self, entity):
        eid = _eid(entity)
        self.entities.pop(eid, None)
        for store in self.components.values():
            store.pop(eid, None)

    def entity_exists(self, entity):
        return _eid(entity) in self.entities

    # -------------------- componentes

    def add_component(self, entity, component):
        self.components[type(component)][_eid(entity)] = component

    def remove_component(self, entity, component_type):
        self.components[component_type].pop(_eid(entity), None)

    def get_component(self, component_type):
        """Retorna o store {entity_id: component} de um tipo."""
        return self.components[component_type]

    def get(self, entity, component_type):
        """Componente de uma entidade específica, ou None."""
        return self.components[component_type].get(_eid(entity))

    def has(self, entity, component_type):
        return _eid(entity) in self.components[component_type]

    # -------------------- recursos

    def add_resource(self, resource):
        self.resources[type(resource)] = resource

    def get_resource(self, resource_type):
        return self.resources[resource_type]

    def try_resource(self, resource_type):
        return self.resources.get(resource_type)
