from datetime import datetime, timezone
from uuid import uuid4

from faststream.rabbit import RabbitBroker, RabbitMessage
from vkbottle import Bot

from config.settings import load_settings
from shared.media_schemas import (
    DeliveryStatusPayloadDTO,
    MediaType,
    MessageEnvelopeDTO,
    MessageKind,
    MessageSendPayloadDTO,
)
from transport.rabbitmq.publisher import publish
from transport.rabbitmq.topology import EXCHANGES, QUEUES, RoutingKeys
from utils.logger import get_logger


logger = get_logger(__name__)


def register_vk_message_consumer(broker: RabbitBroker, bot: Bot) -> None:
    """Register the RabbitMQ consumer for VK estimate message.

    Args:
        broker: RabbitMQ broker used to register the consumer.
        bot: VK bot instance used to send messages.
    """

    @broker.subscriber(QUEUES[RoutingKeys.VK_MESSAGE_SEND], EXCHANGES[RoutingKeys.BOT])
    async def handle_to_vk_message(message: MessageEnvelopeDTO, amqp_message: RabbitMessage):
        logger.info(
            "VK message command received",
            event_name="messaging.receive",
            event_category="messaging",
            event_action="receive",
            event_outcome="success",
            source={"service": "backend"},
            destination={"service": "vk_bot"},
            transport={
                "type": "rabbitmq",
                "exchange": EXCHANGES[RoutingKeys.BOT].name,
                "queue": QUEUES[RoutingKeys.VK_MESSAGE_SEND].name,
                "routing_key": RoutingKeys.VK_MESSAGE_SEND.value,
            },
            correlation={
                "message_id": message.id,
                "operation_id": message.correlation_id,
            },
            data={
                "message_type": message.type,
                "message_kind": message.kind.value,
            },
        )

        if message.kind != MessageKind.COMMAND:
            logger.warning(
                "VK message has invalid kind",
                event_name="messaging.receive",
                event_category="messaging",
                event_action="validate",
                event_outcome="failure",
                correlation={
                    "message_id": message.id,
                    "operation_id": message.correlation_id,
                },
                data={
                    "reason": "invalid_message_kind",
                    "message_kind": message.kind.value,
                },
            )
            return

        if message.type != "message.send":
            logger.warning(
                "VK message has invalid type",
                event_name="messaging.receive",
                event_category="messaging",
                event_action="validate",
                event_outcome="failure",
                correlation={
                    "message_id": message.id,
                    "operation_id": message.correlation_id,
                },
                data={
                    "reason": "invalid_message_type",
                    "message_type": message.type,
                },
            )
            return

        try:
            payload = MessageSendPayloadDTO.model_validate(message.payload)
        except Exception:
            logger.exception(
                "VK message payload validation failed",
                event_name="messaging.receive",
                event_category="messaging",
                event_action="validate",
                event_outcome="failure",
                correlation={
                    "message_id": message.id,
                    "operation_id": message.correlation_id,
                },
                data={
                    "reason": "invalid_payload",
                    "message_type": message.type,
                },
            )
            raise

        if payload.channel_kind != MediaType.VK:
            logger.warning(
                "VK message has wrong channel",
                event_name="messaging.receive",
                event_category="messaging",
                event_action="validate",
                event_outcome="failure",
                correlation={
                    "message_id": message.id,
                    "operation_id": message.correlation_id,
                },
                data={
                    "reason": "wrong_channel",
                    "channel_kind": str(payload.channel_kind),
                },
            )
            return

        if not payload.message.text:
            await publish_feedback(
                broker=broker,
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
                broker=broker,
                envelope=message,
                payload=payload,
                status="failed",
                error_code="missing_chat_id",
                error_text="VK external_chat_id is required",
            )
            return

        try:
            vk_message_id = await bot.api.messages.send(
                peer_id=int(chat_id),
                message=payload.message.text,
                random_id=0,
            )
        except Exception as exc:
            logger.exception(
                "VK message send failed",
                event_name="messenger.message.failed",
                event_category="messaging",
                event_action="send",
                event_outcome="failure",
                destination={"system": "vk"},
                transport={"type": "vk"},
                correlation={
                    "message_id": message.id,
                    "operation_id": message.correlation_id,
                },
                data={
                    "chat_id": chat_id,
                    "error_type": type(exc).__name__,
                },
            )

            await publish_feedback(
                broker=broker,
                envelope=message,
                payload=payload,
                status="failed",
                error_code="VK_API_ERROR",
                error_text=str(exc),
            )
            return

        logger.info(
            "VK message sent",
            event_name="messenger.message.sent",
            event_category="messaging",
            event_action="send",
            event_outcome="success",
            destination={"system": "vk"},
            transport={"type": "vk"},
            correlation={
                "message_id": message.id,
                "operation_id": message.correlation_id,
            },
            data={
                "chat_id": chat_id,
                "external_message_id": (
                    str(vk_message_id)
                    if vk_message_id is not None
                    else None
                ),
            },
        )

        await publish_feedback(
            broker=broker,
            envelope=message,
            payload=payload,
            status="sent",
            external_message_id=(
                str(vk_message_id)
                if vk_message_id is not None
                else None
            ),
        )


async def publish_feedback(*,
    broker: RabbitBroker,
    envelope: MessageEnvelopeDTO,
    payload: MessageSendPayloadDTO,
    status: str,
    external_message_id: str | None = None,
    error_code: str | None = None,
    error_text: str | None = None,
):
    """Register the RabbitMQ consumer for VK estimate message."""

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

    feedback_envelope = MessageEnvelopeDTO(
        id=str(uuid4()),
        kind=MessageKind.EVENT,
        type="message.delivery.status",
        routing_key=RoutingKeys.VK_MESSAGE_FEEDBACK.value,
        schema_version=1,
        tenant_id=envelope.tenant_id,
        company_id=envelope.company_id,
        source="gideone-vk",
        correlation_id=envelope.correlation_id,
        causation_id=envelope.id,
        occurred_at=datetime.now(timezone.utc),
        payload=feedback_payload.model_dump(mode="json"),
    )

    try:
        await publish(feedback_envelope, RoutingKeys.VK_MESSAGE_FEEDBACK)
    except Exception:
        logger.exception(
            "VK delivery feedback publish failed",
            event_name="messaging.publish",
            event_category="messaging",
            event_action="publish",
            event_outcome="failure",
            source={"service": "vk_bot"},
            destination={"service": "backend"},
            transport={
                "type": "rabbitmq",
                "exchange": EXCHANGES[RoutingKeys.BOT].name,
                "queue": QUEUES[RoutingKeys.VK_MESSAGE_FEEDBACK].name,
                "routing_key": (RoutingKeys.VK_MESSAGE_FEEDBACK.value),
            },
            correlation={
                "message_id": feedback_envelope.id,
                "operation_id": envelope.correlation_id,
                "causation_id": envelope.id,
            },
            data={
                "status": status,
                "message_type": feedback_envelope.type,
            },
        )
        raise

    logger.info(
        "VK delivery feedback published",
        event_name="messaging.publish",
        event_category="messaging",
        event_action="publish",
        event_outcome="success",
        source={"service": "vk_bot"},
        destination={"service": "backend"},
        transport={
            "type": "rabbitmq",
            "exchange": EXCHANGES[RoutingKeys.BOT].name,
            "queue": QUEUES[RoutingKeys.VK_MESSAGE_FEEDBACK].name,
            "routing_key": (RoutingKeys.VK_MESSAGE_FEEDBACK.value),
        },
        correlation={
            "message_id": feedback_envelope.id,
            "operation_id": envelope.correlation_id,
            "causation_id": envelope.id,
        },
        data={
            "status": status,
            "message_type": feedback_envelope.type,
        },
    )
