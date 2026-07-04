# genesis/events/bus.py

from collections import defaultdict

from genesis.ecs.resource import Resource


class EventBus(Resource):
    """
    Canal único de comunicação entre sistemas.

    Sistemas nunca se chamam diretamente: publicam eventos e reagem
    a eventos. História e causalidade são opcionais (perfil macro
    roda sem ambas) — a simulação não depende delas.
    """

    def __init__(self, history=None, causal=None):
        self._next_id = 1
        self._subscribers = defaultdict(list)
        self._clock = None
        self.history = history
        self.causal = causal

    def attach_clock(self, clock):
        self._clock = clock

    @property
    def tick(self):
        return self._clock.tick if self._clock else 0

    def subscribe(self, event_type, handler):
        self._subscribers[event_type].append(handler)

    def publish(self, event, cause=None, cause_id=None):
        event.id = self._next_id
        self._next_id += 1
        event.tick = self.tick

        if cause is not None:
            event.cause_id = cause.id
        elif cause_id is not None:
            event.cause_id = cause_id

        if self.history is not None:
            self.history.record(event)
        if self.causal is not None:
            self.causal.record(event)

        for handler in self._subscribers.get(type(event), ()):
            handler(event)

        return event
