# genesis/systems/planning_system.py

from genesis.commands.eat_command import EatCommand
from genesis.commands.move_command import MoveCommand
from genesis.commands.sleep_command import SleepCommand
from genesis.components.belief import Beliefs
from genesis.components.brain import Brain
from genesis.components.memory import MemoryStore
from genesis.components.needs import Needs
from genesis.components.position import Position
from genesis.ecs.query import Query
from genesis.ecs.system import System
from genesis.events.bus import EventBus
from genesis.events.domain import GoalSelected
from genesis.resources.random import RandomSource
from genesis.resources.space import Grid2D


class PlanningSystem(System):
    """
    O cérebro: Needs → Drives → Utility → Goal → Planner.

    Nenhuma linguagem, nenhum if por espécie: só funções de utilidade
    competindo. Crenças (aprendidas) multiplicam drives (sentidos).
    Novos objetivos entram adicionando funções — sem tocar nas atuais.
    """

    WANDER_UTILITY = 0.05

    def update(self, world):
        bus = world.try_resource(EventBus)
        rng = world.get_resource(RandomSource)
        grid = world.get_resource(Grid2D)

        for eid, brain, needs, position, memory in Query(world).all(
            Brain, Needs, Position, MemoryStore
        ):
            # emergência: fome alta invalida qualquer plano que não seja comer
            starving = needs.hunger > 0.9 and brain.goal != "eat"
            if brain.busy and not starving:
                continue
            if starving:
                brain.plan.clear()
                brain.current_command = None
                if needs.asleep:
                    needs.asleep = False

            beliefs = world.get(eid, Beliefs)
            food_weight = beliefs.get("food_priority") if beliefs else 1.0

            # -------- drives (urgência cresce quadraticamente)
            hunger_drive = (needs.hunger ** 2) * food_weight
            rest_drive = (1.0 - needs.energy) ** 2

            # -------- utility: o maior drive vence
            candidates = [
                ("eat", hunger_drive),
                ("sleep", rest_drive),
                ("wander", self.WANDER_UTILITY),
            ]
            goal, utility = max(candidates, key=lambda c: c[1])

            # -------- planner: transforma objetivo em comandos
            if goal == "eat":
                plan = self._plan_eat(position, memory, grid, rng)
                if plan is None:
                    goal, plan = "explore", self._plan_wander(
                        position, grid, rng, radius=8
                    )
            elif goal == "sleep":
                plan = [SleepCommand(duration=150)]
            else:
                plan = self._plan_wander(position, grid, rng, radius=4)

            brain.goal = goal
            brain.utility = round(utility, 4)
            brain.plan = plan

            if bus is not None:
                event = bus.publish(GoalSelected(
                    entity_id=eid, goal=goal, utility=brain.utility,
                ))
                brain.goal_event_id = event.id

    # -------------------- planners

    @staticmethod
    def _plan_eat(position, memory, grid, rng):
        known_food = memory.of_kind("food_seen")
        if not known_food:
            return None
        nearest = min(
            known_food,
            key=lambda m: (
                grid.manhattan(position.x, position.y, m.x, m.y),
                m.x,
                m.y,
            ),
        )
        return [MoveCommand(nearest.x, nearest.y), EatCommand()]

    @staticmethod
    def _plan_wander(position, grid, rng, radius):
        tx, ty = grid.clamp(
            position.x + rng.randint(-radius, radius),
            position.y + rng.randint(-radius, radius),
        )
        return [MoveCommand(tx, ty)]
