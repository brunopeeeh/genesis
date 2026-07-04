# tests/test_events.py

from genesis.events.bus import EventBus
from genesis.events.causal import CausalGraph
from genesis.events.domain import EatCompleted, GoalSelected
from genesis.events.history import EventHistory


def test_publish_assigns_ids_and_notifies_subscribers():
    bus = EventBus()
    received = []
    bus.subscribe(GoalSelected, received.append)

    event = bus.publish(GoalSelected(entity_id=1, goal="eat", utility=0.8))

    assert event.id == 1
    assert received == [event]


def test_history_records_and_filters():
    history = EventHistory()
    bus = EventBus(history=history)

    bus.publish(GoalSelected(entity_id=1, goal="eat"))
    bus.publish(EatCompleted(entity_id=1, food_id=9))

    assert history.count() == 2
    assert history.count(EatCompleted) == 1


def test_causal_chain_links_goal_to_consequence():
    causal = CausalGraph()
    bus = EventBus(causal=causal)

    goal = bus.publish(GoalSelected(entity_id=1, goal="eat", utility=0.9))
    meal = bus.publish(
        EatCompleted(entity_id=1, food_id=5), cause=goal
    )

    chain = causal.chain(meal)
    assert [type(e) for e in chain] == [GoalSelected, EatCompleted]
    assert causal.effects(goal) == [meal]


def test_simulation_runs_without_history_or_causality():
    """Perfil macro: o bus funciona sem nenhuma observabilidade."""
    bus = EventBus(history=None, causal=None)
    event = bus.publish(GoalSelected(entity_id=1, goal="eat"))
    assert event.id == 1
