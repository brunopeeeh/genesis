# genesis/systems/emotion_system.py

from genesis.components.emotion import Emotion
from genesis.components.needs import Needs
from genesis.ecs.query import Query
from genesis.ecs.system import System
from genesis.events.bus import EventBus
from genesis.events.domain import EatCompleted, EmotionChanged, NeedBecameCritical

REPORT_DELTA = 0.3


class EmotionSystem(System):
    """
    Valência e ativação reagem a eventos (comer alegra, crise
    angustia) e decaem ao neutro. Publica EmotionChanged apenas
    em mudanças relevantes.
    """

    def __init__(self):
        self.world = None

    def register(self, world):
        self.world = world
        bus = world.try_resource(EventBus)
        if bus is not None:
            bus.subscribe(EatCompleted, self.on_eat)
            bus.subscribe(NeedBecameCritical, self.on_critical)

    def on_eat(self, event):
        emotion = self.world.get(event.entity_id, Emotion)
        if emotion is not None:
            emotion.valence = min(1.0, emotion.valence + 0.25)
            emotion.arousal = max(0.0, emotion.arousal - 0.05)

    def on_critical(self, event):
        emotion = self.world.get(event.entity_id, Emotion)
        if emotion is not None:
            emotion.valence = max(-1.0, emotion.valence - 0.3)
            emotion.arousal = min(1.0, emotion.arousal + 0.2)

    def update(self, world):
        if self.world is None:
            self.world = world
        bus = world.try_resource(EventBus)

        for eid, emotion, needs in Query(world).all(Emotion, Needs):
            emotion.valence *= 0.995
            emotion.arousal *= 0.995

            delta = emotion.valence - emotion.last_reported
            if abs(delta) >= REPORT_DELTA:
                emotion.last_reported = round(emotion.valence, 4)
                if bus is not None:
                    bus.publish(EmotionChanged(
                        entity_id=eid,
                        valence=round(emotion.valence, 4),
                        delta=round(delta, 4),
                    ))
