# genesis/systems/planning_system.py

from genesis.commands.attack_command import AttackCommand
from genesis.commands.eat_command import EatCommand
from genesis.commands.move_command import MoveCommand
from genesis.commands.sleep_command import SleepCommand
from genesis.components.belief import Beliefs
from genesis.components.brain import Brain
from genesis.components.diet import Diet
from genesis.components.memory import MemoryStore
from genesis.components.needs import Needs
from genesis.components.position import Position
from genesis.ecs.query import Query
from genesis.ecs.system import System
from genesis.events.bus import EventBus
from genesis.events.domain import GoalSelected
from genesis.resources.clock import Clock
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
    FEAR_WINDOW = 40        # ticks em que uma ameaça vista ainda assusta
    FEAR_DRIVE = 0.75       # medo compete forte — mas fome extrema vence

    def update(self, world):
        bus = world.try_resource(EventBus)
        rng = world.get_resource(RandomSource)
        grid = world.get_resource(Grid2D)
        clock = world.get_resource(Clock)

        for eid, brain, needs, position, memory in Query(world).all(
            Brain, Needs, Position, MemoryStore
        ):
            threats = [
                m for m in memory.of_kind("threat_seen")
                if clock.tick - m.tick <= self.FEAR_WINDOW
            ]

            # emergências invalidam qualquer plano em curso:
            # fome alta (se não está indo comer) e ameaça recém-avistada
            starving = needs.hunger > 0.9 and brain.goal != "eat"
            startled = (
                brain.goal != "flee"
                and any(m.tick == clock.tick for m in threats)
            )
            if brain.busy and not (starving or startled):
                continue
            if starving or startled:
                brain.plan.clear()
                brain.current_command = None
                if needs.asleep:
                    needs.asleep = False

            beliefs = world.get(eid, Beliefs)
            food_weight = beliefs.get("food_priority") if beliefs else 1.0
            danger_weight = beliefs.get("danger_priority") if beliefs else 1.0

            # -------- drives (urgência cresce quadraticamente)
            hunger_drive = (needs.hunger ** 2) * food_weight
            rest_drive = (1.0 - needs.energy) ** 2
            fear_drive = (self.FEAR_DRIVE * danger_weight) if threats else 0.0

            # -------- utility: o maior drive vence
            candidates = [
                ("eat", hunger_drive),
                ("sleep", rest_drive),
                ("flee", fear_drive),
                ("wander", self.WANDER_UTILITY),
            ]
            goal, utility = max(candidates, key=lambda c: c[1])

            # -------- planner: transforma objetivo em comandos
            if goal == "eat":
                plan = self._plan_eat(position, memory, grid, rng)
                if plan is None:
                    # sem comida lembrada: predadores caçam presas lembradas
                    diet = world.get(eid, Diet)
                    if diet is not None and diet.prey:
                        hunt_plan = self._plan_hunt(
                            position, memory, grid, clock, diet
                        )
                        if hunt_plan is not None:
                            goal, plan = "hunt", hunt_plan
                if plan is None:
                    goal, plan = "explore", self._plan_wander(
                        position, grid, rng, radius=8
                    )
            elif goal == "sleep":
                plan = [SleepCommand(duration=150)]
            elif goal == "flee":
                plan = self._plan_flee(position, threats, grid)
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
    def _plan_hunt(position, memory, grid, clock, diet):
        """Vai até a presa lembrada mais próxima e ataca."""
        known_prey = [
            m for m in memory.of_kind("prey_seen")
            if clock.tick - m.tick <= 60  # rastro frio não vale a corrida
        ]
        if not known_prey:
            return None
        nearest = min(
            known_prey,
            key=lambda m: (
                grid.manhattan(position.x, position.y, m.x, m.y),
                m.x,
                m.y,
            ),
        )
        return [
            MoveCommand(nearest.x, nearest.y),
            AttackCommand(target_id=nearest.subject_id, damage=diet.damage),
        ]

    @staticmethod
    def _plan_flee(position, threats, grid):
        """Corre na direção oposta à ameaça mais recente."""
        threat = max(threats, key=lambda m: (m.tick, m.x, m.y))
        dx = position.x - threat.x
        dy = position.y - threat.y
        if dx == 0 and dy == 0:
            dx = 1  # ameaça em cima: qualquer direção serve, determinística
        step = lambda d: 6 if d > 0 else (-6 if d < 0 else 0)
        tx, ty = grid.clamp(position.x + step(dx), position.y + step(dy))
        return [MoveCommand(tx, ty)]

    @staticmethod
    def _plan_wander(position, grid, rng, radius):
        tx, ty = grid.clamp(
            position.x + rng.randint(-radius, radius),
            position.y + rng.randint(-radius, radius),
        )
        return [MoveCommand(tx, ty)]
