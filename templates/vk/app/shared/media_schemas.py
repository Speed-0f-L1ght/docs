from datetime import datetime
from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class MediaType(str, Enum):
    """Supported external messaging channels."""

    TG = "telegram"
    VK = "vk"
    MAX = "max"


class MediaConnectDTO(BaseModel):
    """Media link body"""
    token: str
    media_type: MediaType
    media_id: str  # tg_id | vk_id | max_id
    chat_id: str | None = None


class MediaFeedbackDTO(BaseModel):
    """Media feedback response"""
    status: str
    message: str
    media_id: str  
    chat_id: str | int | None = None


class MessageKind(str, Enum):
    """Message envelope categories."""

    COMMAND = "command"
    EVENT = "event"


class MessageType(str, Enum):
    """Supported message and notification event types."""

    MESSAGE_SEND = "message.send"
    MESSAGE_DELIVERY_STATUS = "message.delivery.status"
    NOTIFICATION_SEND = "notification.send"
    NOTIFICATION_DELIVERY_STATUS = "notification.delivery.status"
    MEDIA_CONNECTED = "media.connected"
    MEDIA_CONNECTION_FAILED = "media.connection.failed"


class RecipientDTO(BaseModel):
    """Recipient information for a messaging operation."""

    employee_id: str | UUID | None = None
    role: str = "employee"


class TargetDTO(BaseModel):
    """External messaging target identifiers."""

    external_chat_id: str | None = None
    external_user_id: str | None = None


class MessageContentDTO(BaseModel):
    """Message content and formatting options."""

    text: str | None = None
    parse_mode: str | None = None
    format: str = "plain"


class MessageMetaDTO(BaseModel):
    """Optional metadata associated with a message operation.

    Additional fields are allowed for transport-specific metadata.
    """

    estimate_id: str | UUID | None = None
    notification_id: str | UUID | None = None
    shadow_mode: bool = False
    model_config = {"extra": "allow"}


class MessageSendPayloadDTO(BaseModel):
    """Payload for sending a message through an external channel."""

    channel_kind: MediaType
    recipient: RecipientDTO
    target: TargetDTO
    message: MessageContentDTO
    meta: MessageMetaDTO = Field(default_factory=MessageMetaDTO)


class DeliveryStatusPayloadDTO(BaseModel):
    """Payload containing the delivery status of a sent message."""

    status: str
    message_id: str
    external_message_id: str | None = None
    channel_kind: MediaType
    recipient: RecipientDTO
    target: TargetDTO
    meta: MessageMetaDTO = Field(default_factory=MessageMetaDTO)
    error_code: str | None = None
    error_text: str | None = None
    result: dict[str, Any] = Field(default_factory=dict)


class NotificationContentDTO(BaseModel):
    """Notification content and additional data."""

    title: str | None = None
    text: str
    data: dict[str, Any] = Field(default_factory=dict)


class NotificationSendPayloadDTO(BaseModel):
    """Payload for sending a notification through an external channel."""

    channel_kind: MediaType
    recipient: RecipientDTO | None = None
    target: TargetDTO | None = None
    notification: NotificationContentDTO
    meta: MessageMetaDTO = Field(default_factory=MessageMetaDTO)


class DeliveryStatusEnvelopePayloadDTO(BaseModel):
    """Payload containing the delivery status of an envelope."""

    status: str
    channel_kind: MediaType
    recipient: RecipientDTO | None = None
    target: TargetDTO | None = None
    meta: MessageMetaDTO = Field(default_factory=MessageMetaDTO)
    external_message_id: str | None = None
    error_code: str | None = None
    error_text: str | None = None
    result: dict[str, Any] = Field(default_factory=dict)


class MessageEnvelopeDTO(BaseModel):
    """Common envelope for messages exchanged between services.

    The envelope contains routing, tracing, source, timing, and payload
    information shared by messaging events.
    """

    id: str
    kind: MessageKind
    type: str
    routing_key: str | None = None
    schema_version: int = 1
    tenant_id: str | UUID | None = None
    company_id: str | UUID | None = None
    source: str = "gideone"
    correlation_id: str | None = None
    causation_id: str | None = None
    occurred_at: datetime
    payload: dict[str, Any]
