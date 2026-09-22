import pytest
from faststream.rabbit import RabbitBroker


@pytest.mark.integration
@pytest.mark.asyncio
async def test_rabbitmq_connection(rabbitmq_url):
    # Arrange
    broker = RabbitBroker(rabbitmq_url)

    # Act
    await broker.start()

    # Assert
    assert broker.running

    await broker.stop()