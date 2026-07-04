# genesis/resources/clock.py

from dataclasses import dataclass

from genesis.ecs.resource import Resource


@dataclass(slots=True)
class Clock(Resource):
    tick: int = 0
    day: int = 1
    year: int = 1

    def next(self):
        self.tick += 1

        if self.tick % 100 == 0:
            self.day += 1

        if self.day > 365:
            self.day = 1
            self.year += 1