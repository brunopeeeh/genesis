# genesis/simulation/simulation.py


class Simulation:
    """
    O loop: executa os sistemas em ordem fixa, um tick por vez.
    Sistemas com método `register(world)` são conectados ao EventBus
    no momento em que entram.
    """

    def __init__(self, world):
        self.world = world
        self.systems = []

    def add_system(self, system):
        self.systems.append(system)
        register = getattr(system, "register", None)
        if callable(register):
            register(self.world)

    def step(self):
        for system in self.systems:
            system.update(self.world)

    def run(self, ticks):
        for _ in range(ticks):
            self.step()
