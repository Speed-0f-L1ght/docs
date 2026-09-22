from pydantic import BaseModel

from transport.rabbitmq.broker import broker
from transport.rabbitmq.topology import ROUTES, RoutingKeys


async def publish(message: BaseModel, routing_key: RoutingKeys) -> None:
    route = ROUTES[routing_key]

    await broker.publish(
        message,
        queue=route.queue,
        exchange=route.exchange,
    )
