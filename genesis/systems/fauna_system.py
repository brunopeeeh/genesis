# genesis/systems/fauna_system.py

from genesis.components.food import Food
from genesis.ecs.system import System
from genesis.events.bus import EventBus
from genesis.events.domain import LifecycleAdvanced


class FaunaSystem(System):
    """
    Dá significado ecológico ao ciclo animal, como o FloraSystem
    faz com o vegetal:

      cadáver em decomposição → carniça (Food)
      cadáver em ossos        → a carniça acabou

    O LifecycleSystem continua sem saber o que é um cadáver.
    """

    def __init__(self):
        self.world = None

    def register(self, world):
        self.world = world
        bus = world.try_resource(EventBus)
        if bus is not None:
            bus.subscribe(LifecycleAdvanced, self.on_stage)

    def on_stage(self, event):
        if event.species == "corpse" and event.stage == "bones":
            self.world.remove_component(event.entity_id, Food)

    def update(self, world):
        if self.world is None:
            self.world = world
