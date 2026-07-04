# genesis/systems/aging_system.py

from genesis.components.body import Body
from genesis.ecs.query import Query
from genesis.ecs.system import System


class AgingSystem(System):
    """
    O tempo passa para todos. Além da expectativa de vida, a saúde
    decai — a morte por velhice emerge, não é agendada.
    """

    def update(self, world):
        for eid, body in Query(world).all(Body):
            body.age += 1
            if body.fertility_cooldown > 0:
                body.fertility_cooldown -= 1
            if body.age > body.lifespan:
                body.health = max(0.0, body.health - 0.004)
                if body.dying_of != "starvation":
                    body.dying_of = "old_age"
