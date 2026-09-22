import asyncio

import pytest

from faststream.rabbit import RabbitBroker

from shared.media_schemas import MediaConnectDTO


@pytest.mark.integration
@pytest.mark.asyncio
async def test_media_connect_is_published_to_rabbitmq(rabbitmq_url):
    # Arrange
    broker = RabbitBroker(rabbitmq_url)

    queue = "test_media_link_plane"
    exchange = "test_bot"

    received = asyncio.Future()

    @broker.subscriber(
        queue,
        exchange=exchange,
    )
    async def handle_message(message: dict):
        if not received.done():
            received.set_result(message)

    await broker.start()

    message = MediaConnectDTO(
        token="TEST_TOKEN",
        media_type="vk",
        media_id="100",
        chat_id="200",
    )

    # Act
    await broker.publish(
        message,
        queue=queue,
        exchange=exchange,
    )

    result = await asyncio.wait_for(
        received,
        timeout=5,
    )

    # Assert
    assert result["token"] == "TEST_TOKEN"
    assert result["media_type"] == "vk"
    assert result["media_id"] == "100"
    assert result["chat_id"] == "200"

    await broker.stop()