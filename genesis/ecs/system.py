# genesis/ecs/system.py

from abc import ABC, abstractmethod


class System(ABC):

    @abstractmethod
    def update(self, world):
        pass