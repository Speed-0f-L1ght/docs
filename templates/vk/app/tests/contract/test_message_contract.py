import pytest

pytestmark = pytest.mark.contract

from datetime import datetime, timezone

from pydantic import ValidationError

from shared.media_schemas import (
    MediaType,
    MessageEnvelopeDTO,
    MessageKind,
    MessageType,
    MessageSendPayloadDTO,
    DeliveryStatusPayloadDTO,
)
from shared.media_schemas import MediaConnectDTO


def test_media_connect_dto_contains_required_fields():
    # Arrange
    dto = MediaConnectDTO(
        token="TEST_TOKEN",
        media_type="vk",
        media_id="100",
        chat_id="200",
    )

    # Act
    data = dto.model_dump()

    # Assert
    assert data["token"] == "TEST_TOKEN"
    assert data["media_type"] == "vk"
    assert data["media_id"] == "100"
    assert data["chat_id"] == "200"


def test_message_send_payload_contains_required_fields():
    # Arrange
    payload = MessageSendPayloadDTO(
        channel_kind=MediaType.VK,
        recipient={
            "employee_id": "employee-1",
            "role": "employee",
        },
        target={
            "external_chat_id": "200",
        },
        message={
            "text": "Hello",
        },
    )

    # Act
    data = payload.model_dump(mode="json")

    # Assert
    assert data["channel_kind"] == "vk"
    assert data["recipient"]["employee_id"] == "employee-1"
    assert data["recipient"]["role"] == "employee"
    assert data["target"]["external_chat_id"] == "200"
    assert data["message"]["text"] == "Hello"


def test_message_send_payload_requires_recipient():
    # Arrange
    data = {
        "channel_kind": "vk",
        "target": {
            "external_chat_id": "200",
        },
        "message": {
            "text": "Hello",
        },
    }

    # Act / Assert
    with pytest.raises(ValidationError):
        MessageSendPayloadDTO.model_validate(data)


def test_message_send_envelope_contains_required_fields():
    # Arrange
    envelope = MessageEnvelopeDTO(
        id="message-1",
        kind=MessageKind.COMMAND,
        type=MessageType.MESSAGE_SEND.value,
        routing_key="vk_message_send",
        occurred_at=datetime.now(timezone.utc),
        correlation_id="correlation-1",
        payload={
            "channel_kind": "vk",
            "recipient": {
                "employee_id": "employee-1",
                "role": "employee",
            },
            "target": {
                "external_chat_id": "200",
            },
            "message": {
                "text": "Hello",
            },
        },
    )

    # Act
    data = envelope.model_dump(mode="json")

    # Assert
    assert data["kind"] == "command"
    assert data["type"] == "message.send"
    assert data["routing_key"] == "vk_message_send"
    assert data["correlation_id"] == "correlation-1"
    assert data["payload"]["channel_kind"] == "vk"


def test_delivery_status_payload_contains_required_fields():
    # Arrange
    payload = DeliveryStatusPayloadDTO(
        status="sent",
        message_id="message-1",
        external_message_id="123456",
        channel_kind=MediaType.VK,
        recipient={
            "employee_id": "employee-1",
            "role": "employee",
        },
        target={
            "external_chat_id": "200",
        },
    )

    # Act
    data = payload.model_dump(mode="json")

    # Assert
    assert data["status"] == "sent"
    assert data["message_id"] == "message-1"
    assert data["external_message_id"] == "123456"
    assert data["channel_kind"] == "vk"
    assert data["recipient"]["employee_id"] == "employee-1"
    assert data["target"]["external_chat_id"] == "200"