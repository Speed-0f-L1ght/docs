from faststream.rabbit import RabbitBroker, RabbitMessage
from vkbottle import Bot

from shared.media_schemas import MediaFeedbackDTO
from transport.rabbitmq.topology import EXCHANGES, QUEUES, RoutingKeys
from utils.logger import get_logger


logger = get_logger(__name__)


def register_media_link_consumer(broker: RabbitBroker, bot: Bot) -> None:
    """Register the RabbitMQ consumer for VK media link feedback.

    Args:
        broker: RabbitMQ broker used to register the consumer.
        bot: VK bot instance used to send messages.
    """

    @broker.subscriber(QUEUES[RoutingKeys.VK_FEEDBACK_PLANE], EXCHANGES[RoutingKeys.BOT])
    async def handle_media_link_feedback(message: MediaFeedbackDTO, amqp_message: RabbitMessage):
        logger.info(
            "VK media feedback received",
            event_name="messaging.receive",
            event_category="messaging",
            event_action="receive",
            event_outcome="success",
            source={"service": "backend"},
            destination={"system": "vk"},
            transport={
                "type": "rabbitmq",
                "exchange": EXCHANGES[RoutingKeys.BOT].name,
                "queue": QUEUES[RoutingKeys.VK_FEEDBACK_PLANE].name,
                "routing_key": (RoutingKeys.VK_FEEDBACK_PLANE.value),
            },
            data={
                "media_id": message.media_id,
                "chat_id": message.chat_id,
                "status": message.status,
            },
        )

        try:
            vk_message_id = await bot.api.messages.send(
                peer_id=int(message.chat_id),
                message=message.message,
                random_id=0,
            )

        except Exception as exc:
            logger.exception(
                "VK media feedback send failed",
                event_name="messenger.message.failed",
                event_category="messaging",
                event_action="send",
                event_outcome="failure",
                destination={"system": "vk"},
                transport={"type": "vk"},
                data={
                    "media_id": message.media_id,
                    "chat_id": message.chat_id,
                    "status": message.status,
                    "error_type": type(exc).__name__,
                },
            )
            raise

        logger.info(
            "VK media feedback sent",
            event_name="messenger.message.sent",
            event_category="messaging",
            event_action="send",
            event_outcome="success",
            destination={"system": "vk"},
            transport={"type": "vk"},
            data={
                "media_id": message.media_id,
                "chat_id": message.chat_id,
                "status": message.status,
                "external_message_id": (
                    str(vk_message_id)
                    if vk_message_id is not None
                    else None
                ),
            },
        )
