# genesis/systems/perception_system.py

from genesis.components.body import Body
from genesis.components.food import Food
from genesis.components.memory import MemoryStore
from genesis.components.needs import Needs
from genesis.components.position import Position
from genesis.components.vision import Vision
from genesis.ecs.query import Query
from genesis.ecs.system import System
from genesis.events.bus import EventBus
from genesis.events.domain import MemoryCreated
from genesis.resources.clock import Clock
from genesis.resources.space import Grid2D


class PerceptionSystem(System):
    """
    Observation → Knowledge: o que o agente vê vira memória.
    O cérebro só conhece o mundo através das memórias — nunca
    consulta o estado global diretamente.
    """

    def update(self, world):
        clock = world.get_resource(Clock)
        bus = world.try_resource(EventBus)
        grid = world.get_resource(Grid2D)

        foods = world.get_component(Food)
        bodies = world.get_component(Body)
        positions = world.get_component(Position)

        for eid, vision, position, memory, needs in Query(world).all(
            Vision, Position, MemoryStore, Needs
        ):
            if needs.asleep:
                continue

            nearby = grid.entities_within(position.x, position.y, vision.radius)

            for food_id in nearby:
                if food_id not in foods:
                    continue
                food_pos = positions[food_id]
                is_new = memory.remember(
                    clock.tick, "food_seen", food_id, food_pos.x, food_pos.y
                )
                if is_new and bus is not None:
                    bus.publish(MemoryCreated(
                        entity_id=eid, kind="food_seen", subject_id=food_id,
                    ))

            for other_id in nearby:
                if other_id == eid or other_id not in bodies:
                    continue
                other_pos = positions[other_id]
                memory.remember(
                    clock.tick, "agent_seen", other_id, other_pos.x, other_pos.y
                )
