from vkbottle import GroupEventType
from vkbottle.bot import BotLabeler, Message

from keyboards.common import CommonKeyboard
from services.menu_service import MenuService
from utils.logger import get_logger


logger = get_logger(__name__)


common_router = BotLabeler()
menu_service = MenuService()


@common_router.raw_event(GroupEventType.MESSAGE_EVENT)
async def handle_callback(event: dict):
    """Handle a VK callback event from an interactive message.

    Args:
        event: Raw VK callback event payload.
    """
    obj = event["object"]

    payload = obj.get("payload", {})
    cmd = payload.get("cmd")

    logger.info(
        "VK callback received",
        event_name="messenger.callback.received",
        event_category="messaging",
        event_action="receive",
        event_outcome="success",
        source={"system": "vk"},
        transport={"type": "vk"},
        data={
            "command": cmd,
            "user_id": obj.get("user_id"),
            "peer_id": obj.get("peer_id"),
            "event_id": event.get("event_id"),
        },
    )

    text = ""

    if cmd == "faq":
        text = menu_service.get_faq_text()
    elif cmd == "about":
        text = menu_service.get_about_text()
    elif cmd == "back":
        text = menu_service.get_welcome_text()

    if not text:
        logger.warning(
            "VK callback command is unsupported",
            event_name="messenger.callback.invalid",
            event_category="messaging",
            event_action="validate",
            event_outcome="failure",
            transport={"type": "vk"},
            data={
                "command": cmd,
                "user_id": obj.get("user_id"),
                "peer_id": obj.get("peer_id"),
                "event_id": event.get("event_id"),
            },
        )
        return

    ctx_api = event["ctx_api"]

    try:
        await ctx_api.messages.edit(
            peer_id=obj["peer_id"],
            conversation_message_id=obj["conversation_message_id"],
            message=text,
            keyboard=CommonKeyboard.main(),
        )

        logger.info(
            "VK callback message updated",
            event_name="messenger.message.sent",
            event_category="messaging",
            event_action="update",
            event_outcome="success",
            destination={"system": "vk"},
            transport={"type": "vk"},
            data={
                "command": cmd,
                "user_id": obj.get("user_id"),
                "peer_id": obj.get("peer_id"),
                "event_id": event.get("event_id"),
                "action": "edit",
            },
        )

    except Exception:
        logger.exception(
            "VK callback message update failed",
            event_name="messenger.message.failed",
            event_category="messaging",
            event_action="update",
            event_outcome="failure",
            destination={"system": "vk"},
            transport={"type": "vk"},
            data={
                "command": cmd,
                "user_id": obj.get("user_id"),
                "peer_id": obj.get("peer_id"),
                "event_id": event.get("event_id"),
                "action": "edit",
            },
        )
        return

    event_id = event.get("event_id")

    if not event_id:
        return

    try:
        await ctx_api.messages.send_message_event_answer(
            event_id=event_id,
            user_id=obj["user_id"],
            peer_id=obj["peer_id"],
            event_data='{"type":"show_snackbar","text":"Обновлено"}',
        )

        logger.info(
            "VK callback answer sent",
            event_name="messenger.message.sent",
            event_category="messaging",
            event_action="send",
            event_outcome="success",
            destination={"system": "vk"},
            transport={"type": "vk"},
            data={
                "command": cmd,
                "user_id": obj.get("user_id"),
                "peer_id": obj.get("peer_id"),
                "event_id": event_id,
                "action": "callback_answer",
            },
        )

    except Exception:
        logger.exception(
            "VK callback answer failed",
            event_name="messenger.message.failed",
            event_category="messaging",
            event_action="send",
            event_outcome="failure",
            destination={"system": "vk"},
            transport={"type": "vk"},
            data={
                "command": cmd,
                "user_id": obj.get("user_id"),
                "peer_id": obj.get("peer_id"),
                "event_id": event_id,
                "action": "callback_answer",
            },
        )


@common_router.message()
async def handle_any_message(message: Message):
    """Handle incoming VK messages that are not commands.

    Args:
        message: Incoming VK message.
    """
    text = (message.text or "").strip()

    if text.startswith("/"):
        return

    logger.info(
        "VK message received",
        event_name="messenger.message.received",
        event_category="messaging",
        event_action="receive",
        event_outcome="success",
        source={"system": "vk"},
        transport={"type": "vk"},
        data={
            "user_id": message.from_id,
            "has_text": bool(text),
            "text_length": len(text),
        },
    )

    welcome_text = menu_service.get_welcome_text(str(message.from_id))

    try:
        await message.answer(
            message=welcome_text,
            keyboard=CommonKeyboard.main(),
        )

    except Exception:
        logger.exception(
            "VK welcome message send failed",
            event_name="messenger.message.failed",
            event_category="messaging",
            event_action="send",
            event_outcome="failure",
            destination={"system": "vk"},
            transport={"type": "vk"},
            data={
                "user_id": message.from_id,
                "action": "welcome",
            },
        )
        raise

    logger.info(
        "VK welcome message sent",
        event_name="messenger.message.sent",
        event_category="messaging",
        event_action="send",
        event_outcome="success",
        destination={"system": "vk"},
        transport={"type": "vk"},
        data={
            "user_id": message.from_id,
            "action": "welcome",
        },
    )
