# genesis/systems/clock_system.py

from genesis.ecs.system import System
from genesis.resources.clock import Clock


class ClockSystem(System):

    def update(self, world):

        clock = world.get_resource(Clock)

        clock.next()