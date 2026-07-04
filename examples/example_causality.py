# examples/example_causality.py
#
# "Por que isso aconteceu?" — a pergunta que o Genesis foi feito
# para responder. Roda o perfil micro e imprime a cadeia causal
# de cada refeição.

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# console Windows usa cp1252 por padrão e engasga no desenho da cadeia causal
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from genesis.events.causal import CausalGraph
from genesis.events.domain import EatCompleted
from genesis.events.history import EventHistory
from genesis.resources.configuration import SimulationConfig
from genesis.simulation.builder import build_simulation


def main():
    simulation = build_simulation(SimulationConfig.micro(seed=42))
    simulation.run(1500)

    world = simulation.world
    history = world.get_resource(EventHistory)
    causal = world.get_resource(CausalGraph)

    meals = history.by_type(EatCompleted)
    print(f"{len(meals)} refeições em 15 dias.\n")

    for meal in meals[:5]:
        print(f"EatCompleted no tick {meal.tick} "
              f"(agente {meal.entity_id}, nutrição {meal.nutrition:.2f})")
        for event in causal.chain(meal):
            marker = "└─" if event is meal else "┌─"
            print(f"  {marker} tick {event.tick:>5}: "
                  f"{type(event).__name__} {vars(event)}")
        print()


if __name__ == "__main__":
    main()
