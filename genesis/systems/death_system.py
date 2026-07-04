# genesis/systems/death_system.py

from genesis.components.body import Body
from genesis.components.food import Food
from genesis.components.lifecycle import Lifecycle
from genesis.components.position import Position
from genesis.components.species import Species
from genesis.ecs.query import Query
from genesis.ecs.system import System
from genesis.events.bus import EventBus
from genesis.events.domain import AgentDied
from genesis.resources.stats import Stats

from .flora_system import corpse_stages


class DeathSystem(System):
    """
    Saúde zero = morte. O agente vira um cadáver — que é apenas
    outra entidade com Lifecycle (decaying → bones → soil).
    A morte não encerra nada: alimenta o ciclo seguinte.
    """

    def update(self, world):
        bus = world.try_resource(EventBus)
        stats = world.try_resource(Stats)
        dead = []

        for eid, body in Query(world).all(Body):
            if body.health <= 0.0:
                dead.append((eid, body))

        for eid, body in dead:
            position = world.get(eid, Position)
            x = position.x if position else 0
            y = position.y if position else 0
            reason = body.dying_of or "unknown"

            world.destroy_entity(eid)
            world.create_entity(
                Position(x, y),
                Species("corpse"),
                Lifecycle(stages=corpse_stages()),
                # cadáver fresco é carniça — comida para quem o tem na
                # dieta; o FaunaSystem retira o Food quando restam ossos
                Food(nutrition=0.6),
            )

            if stats is not None:
                stats.deaths += 1
                if reason == "starvation":
                    stats.deaths_by_starvation += 1
                elif reason == "old_age":
                    stats.deaths_by_old_age += 1
                elif reason == "violence":
                    stats.deaths_by_violence += 1

            if bus is not None:
                bus.publish(AgentDied(entity_id=eid, reason=reason, x=x, y=y))
