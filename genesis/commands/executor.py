# genesis/commands/executor.py


class CommandExecutor:
    """
    Consome o plano do Brain, um comando por vez.
    Último estágio do pipeline cognitivo:
    Needs → Drives → Utility → Planner → Executor.
    """

    def run(self, world, entity_id, brain):
        if brain.current_command is None and brain.plan:
            brain.current_command = brain.plan.pop(0)
            brain.current_command.start(world, entity_id)

        if brain.current_command is not None:
            done = brain.current_command.tick(world, entity_id)
            if done:
                brain.current_command = None

        idle = brain.current_command is None and not brain.plan
        if idle:
            brain.goal = "idle"
        return idle
