from pydantic import BaseModel

from transport.rabbitmq.broker import broker
from transport.rabbitmq.topology import ROUTES, RoutingKeys
from utils.logger import get_logger


logger = get_logger(__name__)


async def publish(message: BaseModel, routing_key: RoutingKeys) -> None:
    """Publish a message to the configured RabbitMQ route.

    Args:
        message: Pydantic model containing the message payload.
        routing_key: Routing key used to resolve the target queue and exchange.
    """
    route = ROUTES[routing_key]

    try:
        await broker.publish(
            message,
            queue=route.queue,
            exchange=route.exchange,
        )
    except Exception:
        logger.exception(
            "RabbitMQ message publish failed",
            event_name="messaging.publish",
            event_category="messaging",
            event_action="publish",
            event_outcome="failure",
            source={"service": "vk_bot"},
            transport={
                "type": "rabbitmq",
                "exchange": route.exchange,
                "queue": route.queue,
                "routing_key": routing_key.value,
            },
            data={"message_type": type(message).__name__},
        )
        raise

    logger.info(
        "RabbitMQ message published",
        event_name="messaging.publish",
        event_category="messaging",
        event_action="publish",
        event_outcome="success",
        source={
            "service": "vk_bot",
        },
        transport={
            "type": "rabbitmq",
            "exchange": route.exchange,
            "queue": route.queue,
            "routing_key": routing_key.value,
        },
        data={"message_type": type(message).__name__},
    )
