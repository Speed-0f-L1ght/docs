from unittest.mock import AsyncMock, patch

import pytest

from services.deep_link_service import DeepLinkService


@pytest.fixture
def service() -> DeepLinkService:
    return DeepLinkService()


@pytest.mark.asyncio
async def test_valid_vk_code_publishes_media_connect(service: DeepLinkService):
    # Arrange
    publisher = AsyncMock()

    with patch(
        "services.deep_link_service.publish",
        publisher,
    ):
        # Act
        await service.handle_vk_code(
            code="123456",
            user_id=100,
            peer_id=200,
        )

        # Assert
        publisher.assert_awaited_once()


@pytest.mark.asyncio
async def test_valid_vk_code_publishes_vk_media_type(service: DeepLinkService):
    # Arrange
    publisher = AsyncMock()

    with patch("services.deep_link_service.publish", publisher):
        # Act
        await service.handle_vk_code(
            code="123456",
            user_id=100,
            peer_id=200,
        )

        # Assert
        published_dto = publisher.await_args.args[0]

        assert published_dto["token"] == "123456"
        assert published_dto["media_type"] == "vk"
        assert published_dto["media_id"] == "100"
        assert published_dto["chat_id"] == "200"


@pytest.mark.asyncio
async def test_valid_vk_code_uses_media_link_route(service: DeepLinkService):
    # Arrange
    publisher = AsyncMock()

    with patch("services.deep_link_service.publish", publisher):
        # Act
        await service.handle_vk_code(
            code="123456",
            user_id=100,
            peer_id=200,
        )

        # Assert
        route = publisher.await_args.args[1]

        assert route.value == "media_link_plane"


@pytest.mark.asyncio
async def test_publish_failure_sends_error_message(service: DeepLinkService):
    # Arrange
    publisher = AsyncMock(
        side_effect=RuntimeError("RabbitMQ unavailable"),
    )
    send_message = AsyncMock()

    with patch("services.deep_link_service.publish", publisher):
        # Act
        await service.handle_vk_code(
            code="123456",
            user_id=100,
            peer_id=200,
            send_message=send_message,
        )

        # Assert
        publisher.assert_awaited_once()
        send_message.assert_awaited_once_with("Ошибка привязки аккаунта")


@pytest.mark.asyncio
async def test_publish_failure_does_not_raise_to_user(service: DeepLinkService):
    # Arrange
    publisher = AsyncMock(
        side_effect=RuntimeError("RabbitMQ unavailable"),
    )

    with patch(
        "services.deep_link_service.publish",
        publisher,
    ):
        # Act
        await service.handle_vk_code(
            code="123456",
            user_id=100,
            peer_id=200,
        )

        # Assert
        assert publisher.await_count == 1
