import structlog
from datetime import datetime, timezone
from uuid import uuid4

from faststream.rabbit import RabbitMessage
from maxapi import Bot

from config.settings import load_settings
from transport.rabbitmq.publisher import publish
from transport.rabbitmq.broker import broker
from transport.rabbitmq.topology import QUEUES, EXCHANGES, RoutingKeys
from shared.media_schemas import (
    MessageEnvelopeDTO,
    MessageSendPayloadDTO,
    DeliveryStatusPayloadDTO,
    MessageKind,
    MediaType,
)


logger = structlog.get_logger(__name__)
settings = load_settings()

bot = Bot(settings.bot_token)


@broker.subscriber(QUEUES[RoutingKeys.MAX_MESSAGE_SEND], EXCHANGES[RoutingKeys.BOT])
async def handle_to_max_message(message: MessageEnvelopeDTO, amqp_message: RabbitMessage):
    logger.info(
        "max.message.received",
        envelope_id=message.id,
        correlation_id=message.correlation_id,
        message_type=message.type,
    )

    if message.kind != MessageKind.COMMAND:
        logger.warning(
            "max.message.invalid_kind",
            envelope_id=message.id,
            kind=message.kind,
        )
        return
    if message.type != "message.send":
        logger.warning(
            "max.message.invalid_type",
            envelope_id=message.id,
            message_type=message.type,
        )
        return

    try:
        payload = MessageSendPayloadDTO.model_validate(message.payload)
    except Exception:
        logger.exception("max.message.invalid_payload", envelope_id=message.id)
        raise

    if payload.channel_kind != MediaType.MAX:
        logger.warning(
            "max.message.wrong_channel",
            envelope_id=message.id,
            channel_kind=payload.channel_kind,
        )
        return
    if not payload.message.text:
        await publish_feedback(
            envelope=message,
            payload=payload,
            status="failed",
            error_code="empty_message",
            error_text="Message text is empty",
        )
        return

    chat_id = payload.target.external_chat_id

    if not chat_id:
        await publish_feedback(
            envelope=message,
            payload=payload,
            status="failed",
            error_code="missing_chat_id",
            error_text="MAX external_chat_id is required",
        )
        return

    try:
        external_message_id = await send_max_message(chat_id=chat_id, text=payload.message.text)

    except Exception as exc:
        logger.exception(
            "max.message.send_failed",
            envelope_id=message.id,
            correlation_id=message.correlation_id,
            chat_id=chat_id,
            error=str(exc),
        )

        await publish_feedback(
            envelope=message,
            payload=payload,
            status="failed",
            error_code="MAX_API_ERROR",
            error_text=str(exc),
        )
        return

    await publish_feedback(
        envelope=message,
        payload=payload,
        status="sent",
        external_message_id=external_message_id,
    )
    logger.info(
        "max.message.sent",
        envelope_id=message.id,
        correlation_id=message.correlation_id,
        chat_id=chat_id,
        external_message_id=external_message_id,
    )


async def send_max_message(*, chat_id: str, text: str) -> str | None:
    response = await bot.send_message(chat_id=int(chat_id), text=text)

    if response is None:
        return None

    return str(response)


async def publish_feedback(*,
    envelope: MessageEnvelopeDTO,
    payload: MessageSendPayloadDTO,
    status: str,
    external_message_id: str | None = None,
    error_code: str | None = None,
    error_text: str | None = None,
):
    feedback_payload = DeliveryStatusPayloadDTO(
        status=status,
        message_id=envelope.id,
        external_message_id=external_message_id,
        channel_kind=payload.channel_kind,
        recipient=payload.recipient,
        target=payload.target,
        meta=payload.meta,
        error_code=error_code,
        error_text=error_text,
    )

    feedback_envelope_dto = MessageEnvelopeDTO(
        id=str(uuid4()),
        kind=MessageKind.EVENT,
        type="message.delivery.status",
        routing_key=RoutingKeys.MAX_MESSAGE_FEEDBACK.value,
        schema_version=1,
        tenant_id=envelope.tenant_id,
        company_id=envelope.company_id,
        source="gideone-max",
        correlation_id=envelope.correlation_id,
        causation_id=envelope.id,
        occurred_at=datetime.now(timezone.utc),
        payload=feedback_payload.model_dump(mode="json"),
    )

    await publish(
        feedback_envelope_dto,
        RoutingKeys.MAX_MESSAGE_FEEDBACK,
    )

    logger.info(
        "max.message.feedback_published",
        feedback_id=feedback_envelope_dto.id,
        causation_id=envelope.id,
        status=status,
    )
