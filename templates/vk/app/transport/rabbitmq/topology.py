from dataclasses import dataclass
from enum import Enum

from faststream.rabbit import RabbitExchange, RabbitQueue


DLX_EXCHANGE_NAME = "dlx_exchange"
DLQ_QUEUE_NAME = "dead_letter_queue"


class RoutingKeys(str, Enum):
    """RabbitMQ routing keys used by the VK bot."""

    BOT = "bot"
    MEDIA_LINK_PLANE = "media_link_plane"
    VK_FEEDBACK_PLANE = "vk_feedback_plane"
    MEDIA_LINK_PLANE_DL = "media_link_dl"
    VK_FEEDBACK_PLANE_DL = "vk_feedback_dl"
    VK_MESSAGE_SEND = "vk_message_send"
    VK_MESSAGE_FEEDBACK = "vk_message_feedback"
    VK_MESSAGE_SEND_DL = "vk_message_send_dl"
    VK_MESSAGE_FEEDBACK_DL = "vk_message_feedback_dl"


class ExchangeType(str, Enum):
    """Supported RabbitMQ exchange types."""

    DIRECT = "direct"
    FANOUT = "fanout"
    TOPIC = "topic"


EXCHANGES = {
    RoutingKeys.BOT: RabbitExchange(
        name=RoutingKeys.BOT.value,
        type=ExchangeType.DIRECT,
        durable=True,
    ),
}


QUEUES = {
    RoutingKeys.MEDIA_LINK_PLANE: RabbitQueue(
        name=RoutingKeys.MEDIA_LINK_PLANE.value,
        durable=True,
        arguments={
            "x-dead-letter-exchange": DLX_EXCHANGE_NAME,
            "x-dead-letter-routing-key": (
                RoutingKeys.MEDIA_LINK_PLANE_DL.value
            ),
        },
    ),
    RoutingKeys.VK_FEEDBACK_PLANE: RabbitQueue(
        name=RoutingKeys.VK_FEEDBACK_PLANE.value,
        durable=True,
        arguments={
            "x-dead-letter-exchange": DLX_EXCHANGE_NAME,
            "x-dead-letter-routing-key": (
                RoutingKeys.VK_FEEDBACK_PLANE_DL.value
            ),
        },
    ),
    RoutingKeys.VK_MESSAGE_SEND: RabbitQueue(
        name=RoutingKeys.VK_MESSAGE_SEND.value,
        durable=True,
        arguments={
            "x-dead-letter-exchange": DLX_EXCHANGE_NAME,
            "x-dead-letter-routing-key": (
                RoutingKeys.VK_MESSAGE_SEND_DL.value
            ),
        },
    ),
    RoutingKeys.VK_MESSAGE_FEEDBACK: RabbitQueue(
        name=RoutingKeys.VK_MESSAGE_FEEDBACK.value,
        durable=True,
        arguments={
            "x-dead-letter-exchange": DLX_EXCHANGE_NAME,
            "x-dead-letter-routing-key": (
                RoutingKeys.VK_MESSAGE_FEEDBACK_DL.value
            ),
        },
    ),
}


@dataclass(frozen=True)
class RabbitRoute:
    """RabbitMQ route configuration."""

    queue: RabbitQueue
    exchange: RabbitExchange
    queue: RabbitQueue
    exchange: RabbitExchange


ROUTES = {
    RoutingKeys.MEDIA_LINK_PLANE: RabbitRoute(
        queue=QUEUES[RoutingKeys.MEDIA_LINK_PLANE],
        exchange=EXCHANGES[RoutingKeys.BOT],
    ),
    RoutingKeys.VK_MESSAGE_SEND: RabbitRoute(
        queue=QUEUES[RoutingKeys.VK_MESSAGE_SEND],
        exchange=EXCHANGES[RoutingKeys.BOT],
    ),
    RoutingKeys.VK_MESSAGE_FEEDBACK: RabbitRoute(
        queue=QUEUES[RoutingKeys.VK_MESSAGE_FEEDBACK],
        exchange=EXCHANGES[RoutingKeys.BOT],
    ),
}


DLX_EXCHANGE = RabbitExchange(name=DLX_EXCHANGE_NAME, type=ExchangeType.DIRECT, durable=True)
DLQ_QUEUE = RabbitQueue(name=DLQ_QUEUE_NAME, durable=True)
