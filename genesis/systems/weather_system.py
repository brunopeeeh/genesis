# genesis/systems/weather_system.py

from genesis.ecs.system import System
from genesis.events.bus import EventBus
from genesis.events.domain import WeatherChanged
from genesis.resources.random import RandomSource
from genesis.resources.space import Grid2D
from genesis.resources.weather import Weather


class WeatherSystem(System):
    """
    O clima continua mudando. A água continua evaporando.
    Independe totalmente da existência de agentes.
    """

    def update(self, world):
        weather = world.get_resource(Weather)
        grid = world.get_resource(Grid2D)
        rng = world.get_resource(RandomSource)

        if weather.ticks_remaining <= 0:
            if weather.condition == "sun":
                weather.condition = "rain"
                weather.intensity = round(rng.uniform(0.3, 1.0), 3)
                weather.ticks_remaining = rng.randint(80, 220)
            else:
                weather.condition = "sun"
                weather.intensity = round(rng.uniform(0.4, 1.0), 3)
                weather.ticks_remaining = rng.randint(250, 600)

            bus = world.try_resource(EventBus)
            if bus is not None:
                bus.publish(WeatherChanged(
                    condition=weather.condition,
                    intensity=weather.intensity,
                ))

        weather.ticks_remaining -= 1

        if weather.condition == "rain":
            grid.rain_all(0.004 * weather.intensity)
            grid.evaporate(0.999)
        else:
            grid.evaporate(1.0 - 0.004 * weather.intensity)
