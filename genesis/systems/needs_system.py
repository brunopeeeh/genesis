# genesis/systems/needs_system.py

from genesis.components.body import Body
from genesis.components.genetics import Genome
from genesis.components.needs import Needs
from genesis.ecs.query import Query
from genesis.ecs.system import System
from genesis.events.bus import EventBus
from genesis.events.domain import NeedBecameCritical

HUNGER_CRITICAL = 0.8
ENERGY_CRITICAL = 0.2


class NeedsSystem(System):
    """
    Decaimento fisiológico. Fome no máximo corrói a saúde:
    a morte por inanição é consequência, não regra especial.
    """

    def update(self, world):
        bus = world.try_resource(EventBus)

        for eid, needs, body in Query(world).all(Needs, Body):
            genome = world.get(eid, Genome)
            metabolism = genome.get("metabolism") if genome else 1.0

            hunger_rate = needs.hunger_rate * metabolism
            if needs.asleep:
                hunger_rate *= 0.5
            else:
                needs.energy = max(0.0, needs.energy - needs.energy_rate)

            needs.hunger = min(1.0, needs.hunger + hunger_rate)

            if needs.hunger >= 0.999:
                body.health = max(0.0, body.health - 0.01)
                body.dying_of = "starvation"

            self._fire_critical(bus, eid, needs)

    @staticmethod
    def _fire_critical(bus, eid, needs):
        if needs.hunger >= HUNGER_CRITICAL and not needs.hunger_critical:
            needs.hunger_critical = True
            if bus is not None:
                bus.publish(NeedBecameCritical(
                    entity_id=eid, need="hunger", value=round(needs.hunger, 3),
                ))
        elif needs.hunger < HUNGER_CRITICAL - 0.1:
            needs.hunger_critical = False

        if needs.energy <= ENERGY_CRITICAL and not needs.energy_critical:
            needs.energy_critical = True
            if bus is not None:
                bus.publish(NeedBecameCritical(
                    entity_id=eid, need="energy", value=round(needs.energy, 3),
                ))
        elif needs.energy > ENERGY_CRITICAL + 0.1:
            needs.energy_critical = False
