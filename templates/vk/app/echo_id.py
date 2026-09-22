import logging

import vk_api
from vk_api.longpoll import VkEventType, VkLongPoll


logger = logging.getLogger(__name__)
TOKEN = "__"

vk_session = vk_api.VkApi(token=TOKEN)
vk = vk_session.get_api()
longpoll = VkLongPoll(vk_session)


logger.info(
    "VK bot started",
    event_name="service.started",
    event_category="service",
    event_outcome="success",
    transport={"type": "vk"},
)

for event in longpoll.listen():
    if event.type != VkEventType.MESSAGE_NEW or not event.to_me:
        continue

    user_id = event.user_id
    chat_id = event.chat_id if event.from_chat else None

    logger.info(
        "VK message received",
        event_name="messenger.message.received",
        event_category="messaging",
        event_action="receive",
        event_outcome="success",
        source={"system": "vk"},
        transport={"type": "vk"},
        data={
            "chat_id": chat_id,
            "from_chat": event.from_chat,
            "has_text": bool(event.text),
        },
    )

    vk.messages.send(
        user_id=user_id if not event.from_chat else None,
        peer_id=event.peer_id,
        message=event.text,
        random_id=0,
    )

    logger.info(
        "VK message sent",
        event_name="messenger.message.sent",
        event_category="messaging",
        event_action="send",
        event_outcome="success",
        destination={"system": "vk"},
        transport={"type": "vk"},
        data={"chat_id": chat_id},
    )