from dataclasses import dataclass
from enum import Enum

from faststream.rabbit import RabbitExchange, RabbitQueue


DLX_EXCHANGE_NAME = "dlx_exchange"
DLQ_QUEUE_NAME = "dead_letter_queue"


class RoutingKeys(str, Enum):
    BOT = "bot"

    MEDIA_LINK_PLANE = "media_link_plane"
    MAX_FEEDBACK_PLANE = "max_feedback_plane"

    MEDIA_LINK_PLANE_DL = "media_link_dl"
    MAX_FEEDBACK_PLANE_DL = "max_feedback_dl"

    MAX_MESSAGE_SEND = "max_message_send"
    MAX_MESSAGE_FEEDBACK = "max_message_feedback"

    MAX_MESSAGE_SEND_DL = "max_message_send_dl"
    MAX_MESSAGE_FEEDBACK_DL = "max_message_feedback_dl"


class ExchangeType(str, Enum):
    DIRECT = "direct"
    FANOUT = "fanout"
    TOPIC = "topic"


EXCHANGES = {
    RoutingKeys.BOT: RabbitExchange(
        name=RoutingKeys.BOT.value,
        type=ExchangeType.DIRECT,
        durable=True),
}


QUEUES = {
    RoutingKeys.MEDIA_LINK_PLANE: RabbitQueue(
        name=RoutingKeys.MEDIA_LINK_PLANE.value,
        durable=True,
        arguments={
            "x-dead-letter-exchange": DLX_EXCHANGE_NAME,
            "x-dead-letter-routing-key": RoutingKeys.MEDIA_LINK_PLANE_DL.value,
        },
    ),
    RoutingKeys.MAX_FEEDBACK_PLANE: RabbitQueue(
        name=RoutingKeys.MAX_FEEDBACK_PLANE.value,
        durable=True,
        arguments={
            "x-dead-letter-exchange": DLX_EXCHANGE_NAME,
            "x-dead-letter-routing-key": RoutingKeys.MAX_FEEDBACK_PLANE_DL.value,
        },
    ),
    RoutingKeys.MAX_MESSAGE_SEND: RabbitQueue(
        name=RoutingKeys.MAX_MESSAGE_SEND.value,
        durable=True,
        arguments={
            "x-dead-letter-exchange": DLX_EXCHANGE_NAME,
            "x-dead-letter-routing-key": RoutingKeys.MAX_MESSAGE_SEND_DL.value,
        },
    ),
    RoutingKeys.MAX_MESSAGE_FEEDBACK: RabbitQueue(
        name=RoutingKeys.MAX_MESSAGE_FEEDBACK.value,
        durable=True,
        arguments={
            "x-dead-letter-exchange": DLX_EXCHANGE_NAME,
            "x-dead-letter-routing-key": RoutingKeys.MAX_MESSAGE_FEEDBACK_DL.value,
        },
    ),
}


DLX_EXCHANGE = RabbitExchange(name=DLX_EXCHANGE_NAME, type=ExchangeType.DIRECT, durable=True)
DLQ_QUEUE = RabbitQueue(name=DLQ_QUEUE_NAME, durable=True)


@dataclass(frozen=True)
class RabbitRoute:
    queue: RabbitQueue
    exchange: RabbitExchange


ROUTES = {
    RoutingKeys.MEDIA_LINK_PLANE: RabbitRoute(
        queue=QUEUES[RoutingKeys.MEDIA_LINK_PLANE],
        exchange=EXCHANGES[RoutingKeys.BOT],
    ),

    RoutingKeys.MAX_FEEDBACK_PLANE: RabbitRoute(
        queue=QUEUES[RoutingKeys.MAX_FEEDBACK_PLANE],
        exchange=EXCHANGES[RoutingKeys.BOT],
    ),

    RoutingKeys.MAX_MESSAGE_SEND: RabbitRoute(
        queue=QUEUES[RoutingKeys.MAX_MESSAGE_SEND],
        exchange=EXCHANGES[RoutingKeys.BOT],
    ),

    RoutingKeys.MAX_MESSAGE_FEEDBACK: RabbitRoute(
        queue=QUEUES[RoutingKeys.MAX_MESSAGE_FEEDBACK],
        exchange=EXCHANGES[RoutingKeys.BOT],
    ),
}