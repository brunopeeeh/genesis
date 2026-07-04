# genesis/commands/sleep_command.py

from dataclasses import dataclass

from genesis.components.needs import Needs

from .command import Command


@dataclass
class SleepCommand(Command):
    duration: int = 150
    recovery: float = 0.006
    _remaining: int = 0

    def start(self, world, entity_id):
        self._remaining = self.duration
        needs = world.get(entity_id, Needs)
        if needs is not None:
            needs.asleep = True

    def tick(self, world, entity_id):
        needs = world.get(entity_id, Needs)
        if needs is None:
            return True

        needs.energy = min(1.0, needs.energy + self.recovery)
        self._remaining -= 1

        done = self._remaining <= 0 or needs.energy >= 1.0
        if done:
            needs.asleep = False
        return done
