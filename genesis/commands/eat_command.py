# genesis/commands/eat_command.py

from dataclasses import dataclass

from genesis.components.brain import Brain
from genesis.components.diet import Diet
from genesis.components.food import Food
from genesis.components.lifecycle import Lifecycle
from genesis.components.memory import MemoryStore
from genesis.components.needs import Needs
from genesis.components.position import Position
from genesis.components.species import Species
from genesis.ecs.query import Query
from genesis.events.bus import EventBus
from genesis.events.domain import EatCompleted
from genesis.resources.stats import Stats

from .command import Command


@dataclass
class EatCommand(Command):
    """
    Come a comida presente na célula atual do agente.
    Comida podre nutre metade. Se não há comida, o agente esquece
    a memória que o trouxe aqui (a informação estava errada).
    """

    def tick(self, world, entity_id):
        position = world.get(entity_id, Position)
        needs = world.get(entity_id, Needs)
        if position is None or needs is None:
            return True

        diet = world.get(entity_id, Diet)

        target = None
        for food_id, food, food_pos in Query(world).all(Food, Position):
            if food_pos.x != position.x or food_pos.y != position.y:
                continue
            # só come o que está na dieta (sem dieta, come qualquer Food)
            if diet is not None and diet.food_kinds:
                food_species = world.get(food_id, Species)
                kind = food_species.kind if food_species else ""
                if kind not in diet.food_kinds:
                    continue
            target = (food_id, food)
            break

        memory = world.get(entity_id, MemoryStore)

        if target is None:
            if memory is not None:
                memory.forget_at("food_seen", position.x, position.y)
            return True

        food_id, food = target

        nutrition = food.nutrition
        lifecycle = world.get(food_id, Lifecycle)
        if lifecycle is not None and lifecycle.current.name == "rotting":
            nutrition *= 0.5

        needs.hunger = max(0.0, needs.hunger - nutrition)
        world.destroy_entity(food_id)
        if memory is not None:
            memory.forget_at("food_seen", position.x, position.y)

        stats = world.try_resource(Stats)
        if stats is not None:
            stats.meals += 1

        bus = world.try_resource(EventBus)
        if bus is not None:
            brain = world.get(entity_id, Brain)
            cause_id = brain.goal_event_id if brain else None
            bus.publish(
                EatCompleted(
                    entity_id=entity_id,
                    food_id=food_id,
                    nutrition=nutrition,
                ),
                cause_id=cause_id,
            )
        return True
