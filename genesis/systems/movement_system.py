# genesis/systems/movement_system.py

from genesis.components.body import Body
from genesis.components.motion import MoveOrder
from genesis.components.position import Position
from genesis.ecs.query import Query
from genesis.ecs.system import System
from genesis.resources.space import Grid2D


class MovementSystem(System):
    """
    Move quem tem MoveOrder. O custo vem do terreno (lama = lento).
    O planner nunca soube que a chuva existe — e não precisa saber.
    """

    def update(self, world):
        grid = world.get_resource(Grid2D)
        arrived = []

        for eid, order, position in Query(world).all(MoveOrder, Position):
            body = world.get(eid, Body)
            speed = body.speed if body else 1.0

            order.progress += speed / grid.move_cost(position.x, position.y)

            while order.progress >= 1.0:
                order.progress -= 1.0
                position.x, position.y = grid.step_toward(
                    position.x, position.y, order.target_x, order.target_y
                )
                if (position.x, position.y) == (order.target_x, order.target_y):
                    break

            if (position.x, position.y) == (order.target_x, order.target_y):
                arrived.append(eid)

        for eid in arrived:
            world.remove_component(eid, MoveOrder)
