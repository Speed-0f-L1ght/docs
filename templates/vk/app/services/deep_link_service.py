from shared.media_schemas import MediaConnectDTO
from transport.rabbitmq.publisher import publish
from transport.rabbitmq.topology import RoutingKeys
from utils.logger import get_logger


logger = get_logger(__name__)


class DeepLinkService:
    """Process VK registration codes and link media accounts."""

    async def handle_vk_code(
        self,
        code: str,
        user_id: int,
        peer_id: int,
        send_message=None,
    ) -> None:
        """Process a VK registration code and publish a media link event.

        Args:
            code: VK registration code.
            user_id: VK user identifier.
            peer_id: VK conversation identifier.
            send_message: Optional callback used to send an error message
                to the VK user.
        """
        logger.info(
            "VK registration code received",
            event_name="messenger.deep_link.received",
            event_category="messaging",
            event_action="receive",
            event_outcome="success",
            source={"system": "vk"},
            transport={"type": "vk"},
            data={
                "type": "registration",
                "user_id": user_id,
                "peer_id": peer_id,
                "has_code": bool(code),
            },
        )

        try:
            media_connect_dto = MediaConnectDTO(
                token=code,
                media_type="vk",
                media_id=str(user_id),
                chat_id=str(peer_id),
            )

        except Exception:
            logger.exception(
                "VK media connect payload creation failed",
                event_name="messaging.publish",
                event_category="messaging",
                event_action="prepare",
                event_outcome="failure",
                transport={
                    "type": "rabbitmq",
                },
                data={
                    "media_type": "vk",
                    "user_id": user_id,
                    "peer_id": peer_id,
                },
            )

            if send_message:
                await send_message("Ошибка привязки аккаунта")

            return

        try:
            await publish(
                media_connect_dto.model_dump(),
                RoutingKeys.MEDIA_LINK_PLANE,
            )

        except Exception:
            logger.exception(
                "VK media connect publish failed",
                event_name="messaging.publish",
                event_category="messaging",
                event_action="publish",
                event_outcome="failure",
                source={"service": "vk_bot"},
                destination={"service": "backend"},
                transport={
                    "type": "rabbitmq",
                    "routing_key": RoutingKeys.MEDIA_LINK_PLANE.value,
                },
                data={
                    "media_type": "vk",
                    "media_id": str(user_id),
                    "chat_id": str(peer_id),
                },
            )

            if send_message:
                await send_message("Ошибка привязки аккаунта")

            return

        logger.info(
            "VK media connect published",
            event_name="messaging.publish",
            event_category="messaging",
            event_action="publish",
            event_outcome="success",
            source={"service": "vk_bot"},
            destination={"service": "backend"},
            transport={
                "type": "rabbitmq",
                "routing_key": RoutingKeys.MEDIA_LINK_PLANE.value,
            },
            data={
                "media_type": "vk",
                "media_id": str(user_id),
                "chat_id": str(peer_id),
            },
        )
