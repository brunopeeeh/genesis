# genesis/systems/action_system.py

from genesis.commands.executor import CommandExecutor
from genesis.components.brain import Brain
from genesis.ecs.query import Query
from genesis.ecs.system import System


class ActionSystem(System):
    """Executor: consome o plano de cada cérebro, um comando por tick."""

    def __init__(self):
        self.executor = CommandExecutor()

    def update(self, world):
        for eid, brain in Query(world).all(Brain):
            self.executor.run(world, eid, brain)
