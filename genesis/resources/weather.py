# genesis/resources/weather.py

from dataclasses import dataclass

from genesis.ecs.resource import Resource


@dataclass
class Weather(Resource):
    """Estado climático global. Muda mesmo que todos os agentes morram."""

    condition: str = "sun"  # "sun" | "rain"
    intensity: float = 0.5
    ticks_remaining: int = 0
