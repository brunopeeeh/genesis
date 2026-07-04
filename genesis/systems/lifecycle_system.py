# genesis/systems/lifecycle_system.py

from genesis.components.lifecycle import Lifecycle
from genesis.components.position import Position
from genesis.components.species import Species
from genesis.ecs.query import Query
from genesis.ecs.system import System
from genesis.events.bus import EventBus
from genesis.events.domain import LifecycleAdvanced, LifecycleCompleted


class LifecycleSystem(System):
    """
    Avança QUALQUER ciclo — árvore, fruto, cadáver — sem saber o que
    ele é. Sistemas de domínio reagem aos eventos publicados aqui.
    Quando o último estágio termina, a entidade deixa de existir:
    todo ciclo termina em transformação, não em permanência.
    """

    def update(self, world):
        bus = world.try_resource(EventBus)
        completed = []

        for eid, lifecycle in Query(world).all(Lifecycle):
            lifecycle.timer += 1
            if lifecycle.timer < lifecycle.current.duration:
                continue

            lifecycle.timer = 0
            lifecycle.index += 1

            species = world.get(eid, Species)
            kind = species.kind if species else ""

            if lifecycle.index >= len(lifecycle.stages):
                completed.append((eid, kind))
                continue

            if bus is not None:
                bus.publish(LifecycleAdvanced(
                    entity_id=eid,
                    species=kind,
                    stage=lifecycle.current.name,
                ))

        for eid, kind in completed:
            position = world.get(eid, Position)
            if bus is not None:
                bus.publish(LifecycleCompleted(
                    entity_id=eid,
                    species=kind,
                    x=position.x if position else 0,
                    y=position.y if position else 0,
                ))
            world.destroy_entity(eid)
