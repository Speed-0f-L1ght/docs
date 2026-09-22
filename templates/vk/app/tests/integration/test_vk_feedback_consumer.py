import asyncio
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock

import pytest
from faststream.rabbit import RabbitBroker

from shared.media_schemas import (
    MediaType,
    MessageEnvelopeDTO,
    MessageKind,
    MessageType,
)
from transport.rabbitmq.consumers.vk_message_consumer import (
    register_vk_message_consumer,
)
from transport.rabbitmq.topology import (
    EXCHANGES,
    QUEUES,
    RoutingKeys,
)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_vk_message_is_consumed_and_sent_to_vk(
    rabbitmq_url,
):
    # Arrange
    broker = RabbitBroker(rabbitmq_url)

    bot = MagicMock()
    bot.api.messages.send = AsyncMock(
        return_value=123,
    )

    register_vk_message_consumer(
        broker,
        bot,
    )

    await broker.start()

    message = MessageEnvelopeDTO(
        id="message-1",
        kind=MessageKind.COMMAND,
        type=MessageType.MESSAGE_SEND.value,
        routing_key=RoutingKeys.VK_MESSAGE_SEND.value,
        schema_version=1,
        tenant_id="tenant-1",
        company_id="company-1",
        source="backend",
        correlation_id="operation-1",
        causation_id=None,
        occurred_at=datetime(
            2026,
            1,
            1,
            tzinfo=timezone.utc,
        ),
        payload={
            "channel_kind": MediaType.VK.value,
            "recipient": {
                "employee_id": "employee-1",
                "role": "employee",
            },
            "target": {
                "external_chat_id": "200",
            },
            "message": {
                "text": "Hello",
                "format": "plain",
            },
        },
    )

    # Act
    await broker.publish(
        message,
        queue=QUEUES[RoutingKeys.VK_MESSAGE_SEND],
        exchange=EXCHANGES[RoutingKeys.BOT],
    )

    for _ in range(50):
        if bot.api.messages.send.await_count:
            break

        await asyncio.sleep(0.1)

    # Assert
    bot.api.messages.send.assert_awaited_once_with(
        peer_id=200,
        message="Hello",
        random_id=0,
    )

    await broker.stop()