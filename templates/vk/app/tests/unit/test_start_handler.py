from unittest.mock import AsyncMock

import pytest

from handlers.start import (
    extract_text,
    extract_vk_code,
    on_message,
    VK_CODE_PATTERN,
)


def test_extract_text_returns_stripped_message():
    # Arrange
    message = AsyncMock()
    message.text = "  123456  "

    # Act
    result = extract_text(message)

    # Assert
    assert result == "123456"


def test_extract_text_returns_empty_string_for_none():
    # Arrange
    message = AsyncMock()
    message.text = None

    # Act
    result = extract_text(message)

    # Assert
    assert result == ""


def test_extract_vk_code_returns_valid_code():
    # Arrange
    text = "123456"

    # Act
    result = extract_vk_code(text)

    # Assert
    assert result == "123456"


@pytest.mark.parametrize(
    "text",
    [
        "",
        "12345",
        "1234567",
        "12345a",
        "abcdef",
        "123 456",
        "123456x",
    ],
)
def test_extract_vk_code_rejects_invalid_code(text):
    # Act
    result = extract_vk_code(text)

    # Assert
    assert result is None


@pytest.mark.asyncio
async def test_registration_code_is_passed_to_deep_link_service(
    monkeypatch,
):
    # Arrange
    message = AsyncMock()
    message.from_id = 100
    message.peer_id = 200
    message.text = "123456"

    deep_link_service = AsyncMock()

    monkeypatch.setattr(
        "handlers.start.service",
        deep_link_service,
    )

    # Act
    await on_message(message)

    # Assert
    deep_link_service.handle_vk_code.assert_awaited_once_with(
        code="123456",
        user_id=100,
        peer_id=200,
        send_message=message.answer,
    )

    message.answer.assert_not_awaited()


@pytest.mark.asyncio
async def test_non_registration_message_sends_welcome(
    monkeypatch,
):
    # Arrange
    message = AsyncMock()
    message.from_id = 100
    message.peer_id = 200
    message.text = "Привет"

    menu_service = AsyncMock()
    menu_service.get_welcome_text.return_value = "Добро пожаловать"

    deep_link_service = AsyncMock()

    monkeypatch.setattr(
        "handlers.start.menu",
        menu_service,
    )
    monkeypatch.setattr(
        "handlers.start.service",
        deep_link_service,
    )

    # Act
    await on_message(message)

    # Assert
    menu_service.get_welcome_text.assert_called_once_with()

    message.answer.assert_awaited_once()

    deep_link_service.handle_vk_code.assert_not_awaited()


@pytest.mark.asyncio
async def test_registration_code_does_not_send_welcome(
    monkeypatch,
):
    # Arrange
    message = AsyncMock()
    message.from_id = 100
    message.peer_id = 200
    message.text = "123456"

    deep_link_service = AsyncMock()
    menu_service = AsyncMock()

    monkeypatch.setattr(
        "handlers.start.service",
        deep_link_service,
    )
    monkeypatch.setattr(
        "handlers.start.menu",
        menu_service,
    )

    # Act
    await on_message(message)

    # Assert
    deep_link_service.handle_vk_code.assert_awaited_once()
    menu_service.get_welcome_text.assert_not_called()
    message.answer.assert_not_awaited()
