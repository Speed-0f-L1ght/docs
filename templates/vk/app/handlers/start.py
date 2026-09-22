import re

from vkbottle.bot import BotLabeler, Message

from keyboards.common import CommonKeyboard
from services.deep_link_service import DeepLinkService
from services.menu_service import MenuService
from utils.logger import get_logger


logger = get_logger(__name__)


start_router = BotLabeler()
service = DeepLinkService()
menu = MenuService()

VK_CODE_PATTERN = r"^\d{6}$"


def extract_text(message: Message) -> str:
    """Extract normalized text from a VK message.

    Args:
        message: Incoming VK message.

    Returns:
        Stripped message text. Returns an empty string if the message has no text.
    """
    return (message.text or "").strip()


def extract_vk_code(text: str) -> str | None:
    """Extract a six-digit VK registration code from message text.

    Args:
        text: Message text to validate.

    Returns:
        Registration code if the text contains exactly six digits, otherwise None.
    """
    text = text.strip()

    if re.match(VK_CODE_PATTERN, text):
        return text

    return None


@start_router.message()
async def on_message(message: Message):
    """Handle incoming VK messages and registration codes.

    Args:
        message: Incoming VK message.
    """
    user_id = message.from_id
    peer_id = message.peer_id
    text = extract_text(message)

    logger.info(
        "VK message received",
        event_name="messenger.message.received",
        event_category="messaging",
        event_action="receive",
        event_outcome="success",
        source={"system": "vk"},
        transport={"type": "vk"},
        data={
            "user_id": user_id,
            "peer_id": peer_id,
            "has_text": bool(text),
            "text_length": len(text),
        },
    )

    vk_code = extract_vk_code(text)

    if vk_code:
        logger.info(
            "VK registration code detected",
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
                "has_code": True,
            },
        )

        await service.handle_vk_code(
            code=vk_code,
            user_id=user_id,
            peer_id=peer_id,
            send_message=message.answer,
        )
        return

    try:
        await message.answer(
            menu.get_welcome_text(),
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
                "user_id": user_id,
                "peer_id": peer_id,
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
            "user_id": user_id,
            "peer_id": peer_id,
            "action": "welcome",
        },
    )
