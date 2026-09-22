import structlog

from maxapi import Bot
from faststream.rabbit import RabbitMessage

from config.settings import load_settings
from transport.rabbitmq.publisher import publish
from transport.rabbitmq.broker import broker
from transport.rabbitmq.topology import QUEUES, EXCHANGES, RoutingKeys
from shared.schemas import MediaFeedbackDTO


logger = structlog.get_logger(__name__)

settings = load_settings()
bot = Bot(settings.bot_token)


@broker.subscriber(QUEUES[RoutingKeys.MAX_FEEDBACK_PLANE], EXCHANGES[RoutingKeys.BOT])
async def handle_media_link_feedback(message: MediaFeedbackDTO, amqp_message: RabbitMessage):
    try:
        logger.info(
            "Media feedback received",
            event_type="MEDIA_FEEDBACK_PLANE",
            media_id=message.media_id,
            status=message.status,
            text=message.message,
        )

        await bot.send_message(chat_id=int(message.chat_id), text=message.message)

        logger.info(
            "Media feedback sent to MAX",
            event_type="MEDIA_FEEDBACK_PLANE",
            chat_id=message.chat_id,
            media_id=message.media_id,
        )

    except Exception:
        logger.exception(
            "Failed to send media feedback to MAX",
            event_type="MEDIA_FEEDBACK_PLANE",
            media_id=message.media_id,
            chat_id=message.chat_id,
        )
