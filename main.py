# main.py — demonstração narrada (perfil micro)

from genesis.events.bus import EventBus
from genesis.events.causal import CausalGraph
from genesis.events.domain import (
    AgentDied, ChildBorn, EatCompleted, WeatherChanged,
)
from genesis.events.history import EventHistory
from genesis.components.identity import Identity
from genesis.observability.snapshot import state_hash
from genesis.resources.clock import Clock
from genesis.resources.configuration import SimulationConfig
from genesis.resources.stats import Stats
from genesis.simulation.builder import build_simulation


def main():
    simulation = build_simulation(SimulationConfig.micro(seed=42))
    world = simulation.world
    bus = world.get_resource(EventBus)

    def narrate(text):
        clock = world.get_resource(Clock)
        print(f"[dia {clock.day:>3}] {text}")

    def name_of(eid):
        identity = world.get(eid, Identity)
        return identity.name if identity else f"#{eid}"

    bus.subscribe(WeatherChanged, lambda e: narrate(
        "começou a chover" if e.condition == "rain" else "o sol voltou"
    ))
    bus.subscribe(EatCompleted, lambda e: narrate(
        f"{name_of(e.entity_id)} comeu (nutrição {e.nutrition:.2f})"
    ))
    bus.subscribe(ChildBorn, lambda e: narrate(
        f"nasceu {name_of(e.child_id)} (geração {e.generation})"
    ))
    bus.subscribe(AgentDied, lambda e: narrate(
        f"agente #{e.entity_id} morreu ({e.reason})"
    ))

    print("=== Genesis — perfil micro, seed 42 ===\n")
    simulation.run(3000)

    stats = world.get_resource(Stats)
    history = world.get_resource(EventHistory)
    causal = world.get_resource(CausalGraph)

    print("\n=== 30 dias depois ===")
    print(f"nascimentos: {stats.births} | mortes: {stats.deaths} "
          f"(fome {stats.deaths_by_starvation}, velhice {stats.deaths_by_old_age})")
    print(f"refeições: {stats.meals} | árvores brotadas: {stats.trees_sprouted}")
    print(f"eventos registrados: {history.count()}")
    print(f"hash do estado final: {state_hash(world)[:16]}…")

    meals = history.by_type(EatCompleted)
    if meals:
        print("\nPor que a última refeição aconteceu? (cadeia causal)")
        for event in causal.chain(meals[-1]):
            print(f"  tick {event.tick:>5}: {type(event).__name__}")


if __name__ == "__main__":
    main()
