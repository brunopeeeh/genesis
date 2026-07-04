# genesis/systems/reflection_system.py

from genesis.components.belief import Beliefs
from genesis.components.memory import MemoryStore
from genesis.components.position import Position
from genesis.ecs.query import Query
from genesis.ecs.system import System
from genesis.events.bus import EventBus
from genesis.events.domain import BeliefChanged
from genesis.resources.clock import Clock
from genesis.resources.space import Grid2D

REFLECT_EVERY = 100     # uma vez por dia
RECENT_WINDOW = 300     # memórias dos últimos 3 dias contam
SOCIAL_RADIUS = 3
DIFFUSION = 0.05        # transmissão social de crenças


class ReflectionSystem(System):
    """
    Memória → Crença. Uma vez por dia o agente sintetiza o que viu
    em pesos numéricos: pouca comida vista → food_priority sobe (a
    Utility passa a valorizar comer). Crenças também se difundem
    entre vizinhos — o embrião da cultura. Tudo matemática, zero texto.
    """

    def update(self, world):
        clock = world.get_resource(Clock)
        if clock.tick == 0 or clock.tick % REFLECT_EVERY != 0:
            return

        bus = world.try_resource(EventBus)

        rows = list(Query(world).all(Beliefs, MemoryStore, Position))

        # -------- síntese individual: escassez percebida
        for eid, beliefs, memory, _ in rows:
            recent_food = [
                m for m in memory.of_kind("food_seen")
                if clock.tick - m.tick <= RECENT_WINDOW
            ]
            target = max(0.6, min(1.6, 1.6 - 0.15 * len(recent_food)))
            old = beliefs.get("food_priority")
            new = round(old * 0.8 + target * 0.2, 4)
            beliefs.set("food_priority", new)

            if bus is not None and abs(new - old) > 0.02:
                bus.publish(BeliefChanged(
                    entity_id=eid, concept="food_priority",
                    old_value=round(old, 4), new_value=new,
                ))

            # -------- perigo vivido: quem viu ameaças fica mais medroso
            recent_threats = [
                m for m in memory.of_kind("threat_seen")
                if clock.tick - m.tick <= RECENT_WINDOW
            ]
            if recent_threats or "danger_priority" in beliefs.weights:
                target = min(1.8, 1.0 + 0.25 * len(recent_threats))
                old = beliefs.get("danger_priority")
                new = round(old * 0.8 + target * 0.2, 4)
                beliefs.set("danger_priority", new)

                if bus is not None and abs(new - old) > 0.02:
                    bus.publish(BeliefChanged(
                        entity_id=eid, concept="danger_priority",
                        old_value=round(old, 4), new_value=new,
                    ))

        # -------- difusão social: crenças convergem entre vizinhos
        # o índice da percepção está defasado (houve movimento e
        # nascimentos desde então); reconstruir custa O(N) uma vez por dia
        grid = world.get_resource(Grid2D)
        grid.rebuild_index(world.get_component(Position))
        beliefs_by_id = {eid: beliefs for eid, beliefs, _, _ in rows}

        updates = {}
        for eid, beliefs, _, position in rows:
            neighbors = [
                beliefs_by_id[other_id].get("food_priority")
                for other_id in grid.entities_within(
                    position.x, position.y, SOCIAL_RADIUS
                )
                if other_id != eid and other_id in beliefs_by_id
            ]
            if neighbors:
                mean = sum(neighbors) / len(neighbors)
                mine = beliefs.get("food_priority")
                updates[eid] = round(mine + (mean - mine) * DIFFUSION, 4)

        for eid, beliefs, _, _ in rows:
            if eid in updates:
                beliefs.set("food_priority", updates[eid])
