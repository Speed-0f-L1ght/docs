from unittest.mock import AsyncMock, MagicMock

import pytest

from handlers.common import handle_any_message, handle_callback


def build_callback_event(*,
    command: str,
    event_id: str = "event-1",
):
    ctx_api = MagicMock()

    ctx_api.messages.edit = AsyncMock()
    ctx_api.messages.send_message_event_answer = AsyncMock()

    return {
        "object": {
            "payload": {
                "cmd": command,
            },
            "peer_id": 200,
            "conversation_message_id": 300,
            "user_id": 100,
        },
        "ctx_api": ctx_api,
        "event_id": event_id,
    }


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "command,method_name",
    [
        ("faq", "get_faq_text"),
        ("about", "get_about_text"),
        ("back", "get_welcome_text"),
    ],
)
async def test_callback_updates_message(
    monkeypatch,
    command,
    method_name,
):
    # Arrange
    event = build_callback_event(command=command)

    menu_service = MagicMock()
    expected_text = f"{command} text"

    getattr(menu_service, method_name).return_value = expected_text

    monkeypatch.setattr(
        "handlers.common.menu_service",
        menu_service,
    )

    # Act
    await handle_callback(event)

    # Assert
    event["ctx_api"].messages.edit.assert_awaited_once()

    call = event["ctx_api"].messages.edit.await_args

    assert call.kwargs["peer_id"] == 200
    assert call.kwargs["conversation_message_id"] == 300
    assert call.kwargs["message"] == expected_text


@pytest.mark.asyncio
async def test_unknown_callback_is_ignored(monkeypatch):
    # Arrange
    event = build_callback_event(command="unknown")

    menu_service = MagicMock()
    menu_service.get_faq_text.return_value = ""
    menu_service.get_about_text.return_value = ""
    menu_service.get_welcome_text.return_value = ""

    monkeypatch.setattr(
        "handlers.common.menu_service",
        menu_service,
    )

    # Act
    await handle_callback(event)

    # Assert
    event["ctx_api"].messages.edit.assert_not_awaited()
    event["ctx_api"].messages.send_message_event_answer.assert_not_awaited()


@pytest.mark.asyncio
async def test_callback_answer_is_sent(monkeypatch):
    # Arrange
    event = build_callback_event(
        command="faq",
        event_id="event-123",
    )

    menu_service = MagicMock()
    menu_service.get_faq_text.return_value = "FAQ"

    monkeypatch.setattr(
        "handlers.common.menu_service",
        menu_service,
    )

    # Act
    await handle_callback(event)

    # Assert
    event[
        "ctx_api"
    ].messages.send_message_event_answer.assert_awaited_once_with(
        event_id="event-123",
        user_id=100,
        peer_id=200,
        event_data='{"type":"show_snackbar","text":"Обновлено"}',
    )


@pytest.mark.asyncio
async def test_callback_without_event_id_does_not_send_answer(monkeypatch):
    # Arrange
    event = build_callback_event(
        command="faq",
    )
    event.pop("event_id")

    menu_service = MagicMock()
    menu_service.get_faq_text.return_value = "FAQ"

    monkeypatch.setattr(
        "handlers.common.menu_service",
        menu_service,
    )

    # Act
    await handle_callback(event)

    # Assert
    event[
        "ctx_api"
    ].messages.send_message_event_answer.assert_not_awaited()


@pytest.mark.asyncio
async def test_ordinary_message_sends_welcome(monkeypatch):
    # Arrange
    message = AsyncMock()
    message.text = "Привет"
    message.from_id = 100

    menu_service = MagicMock()
    menu_service.get_welcome_text.return_value = "Добро пожаловать"

    keyboard = object()

    monkeypatch.setattr(
        "handlers.common.menu_service",
        menu_service,
    )
    monkeypatch.setattr(
        "handlers.common.CommonKeyboard.main",
        lambda: keyboard,
    )

    # Act
    await handle_any_message(message)

    # Assert
    menu_service.get_welcome_text.assert_called_once_with("100")

    message.answer.assert_awaited_once_with(
        message="Добро пожаловать",
        keyboard=keyboard,
    )


@pytest.mark.asyncio
async def test_command_message_is_ignored(monkeypatch):
    # Arrange
    message = AsyncMock()
    message.text = "/start"

    # Act
    result = await handle_any_message(message)

    # Assert
    assert result is None
    message.answer.assert_not_awaited()