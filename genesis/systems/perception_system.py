# genesis/systems/perception_system.py

from genesis.components.body import Body
from genesis.components.diet import Diet
from genesis.components.food import Food
from genesis.components.memory import MemoryStore
from genesis.components.needs import Needs
from genesis.components.position import Position
from genesis.components.species import Species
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
        species = world.get_component(Species)
        diets = world.get_component(Diet)

        for eid, vision, position, memory, needs in Query(world).all(
            Vision, Position, MemoryStore, Needs
        ):
            if needs.asleep:
                continue

            my_diet = diets.get(eid)
            my_species = species.get(eid)
            my_kind = my_species.kind if my_species else ""

            nearby = grid.entities_within(position.x, position.y, vision.radius)

            for food_id in nearby:
                if food_id not in foods:
                    continue
                # só o que está na dieta vira memória de comida
                if my_diet is not None and my_diet.food_kinds:
                    food_species = species.get(food_id)
                    kind = food_species.kind if food_species else ""
                    if kind not in my_diet.food_kinds:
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

                other_species = species.get(other_id)
                other_kind = other_species.kind if other_species else ""

                # quem está na minha dieta é presa
                if my_diet is not None and other_kind in my_diet.prey:
                    memory.remember(
                        clock.tick, "prey_seen", other_id, other_pos.x, other_pos.y
                    )

                # quem me tem na dieta dele é ameaça
                other_diet = diets.get(other_id)
                if other_diet is not None and my_kind in other_diet.prey:
                    is_new = memory.remember(
                        clock.tick, "threat_seen", other_id,
                        other_pos.x, other_pos.y,
                    )
                    if is_new and bus is not None:
                        bus.publish(MemoryCreated(
                            entity_id=eid, kind="threat_seen",
                            subject_id=other_id,
                        ))
