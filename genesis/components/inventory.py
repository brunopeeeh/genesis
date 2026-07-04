# genesis/components/inventory.py

from dataclasses import dataclass, field
from typing import Dict

from genesis.ecs.component import Component


@dataclass
class Inventory(Component):
    items: Dict[str, int] = field(default_factory=dict)

    def add(self, item, quantity=1):
        self.items[item] = self.items.get(item, 0) + quantity

    def take(self, item, quantity=1):
        have = self.items.get(item, 0)
        taken = min(have, quantity)
        if taken:
            self.items[item] = have - taken
            if self.items[item] == 0:
                del self.items[item]
        return taken
