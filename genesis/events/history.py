# genesis/events/history.py

from collections import deque

from genesis.ecs.resource import Resource


class EventHistory(Resource):
    """
    Registro cronológico de tudo que aconteceu na simulação.
    `max_events=None` significa ilimitado (perfis micro/média).
    """

    def __init__(self, max_events=None):
        self.events = deque(maxlen=max_events)

    def record(self, event):
        self.events.append(event)

    def by_type(self, event_type):
        return [e for e in self.events if isinstance(e, event_type)]

    def by_tick(self, tick):
        return [e for e in self.events if e.tick == tick]

    def tail(self, n=10):
        return list(self.events)[-n:]

    def count(self, event_type=None):
        if event_type is None:
            return len(self.events)
        return sum(1 for e in self.events if isinstance(e, event_type))
