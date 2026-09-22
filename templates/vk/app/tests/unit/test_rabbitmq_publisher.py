from unittest.mock import AsyncMock, patch

import pytest

from shared.media_schemas import MediaConnectDTO
from transport.rabbitmq.publisher import publish
from transport.rabbitmq.topology import RoutingKeys


@pytest.mark.asyncio
async def test_publish_sends_message_to_configured_route():
    # Arrange
    message = MediaConnectDTO(
        token="TEST_TOKEN",
        media_type="vk",
        media_id="100",
        chat_id="200",
    )

    broker_publish = AsyncMock()

    with patch(
        "transport.rabbitmq.publisher.broker.publish",
        broker_publish,
    ):
        # Act
        await publish(
            message,
            RoutingKeys.MEDIA_LINK_PLANE,
        )

        # Assert
        broker_publish.assert_awaited_once()


@pytest.mark.asyncio
async def test_publish_uses_route_configuration():
    # Arrange
    message = MediaConnectDTO(
        token="TEST_TOKEN",
        media_type="vk",
        media_id="100",
        chat_id="200",
    )

    broker_publish = AsyncMock()

    with patch(
        "transport.rabbitmq.publisher.broker.publish",
        broker_publish,
    ):
        # Act
        await publish(
            message,
            RoutingKeys.MEDIA_LINK_PLANE,
        )

        # Assert
        kwargs = broker_publish.await_args.kwargs

        assert kwargs["queue"]
        assert kwargs["exchange"]