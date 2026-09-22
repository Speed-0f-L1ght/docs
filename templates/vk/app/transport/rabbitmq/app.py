from faststream import FastStream

from config.settings import load_settings
from transport.rabbitmq.broker import broker
from transport.rabbitmq.consumers.media_link_consumer import register_media_link_consumer
from transport.rabbitmq.consumers.vk_message_consumer import register_vk_message_consumer
from vkbottle import Bot


settings = load_settings()
bot = Bot(settings.bot_token)

register_vk_message_consumer(broker, bot)
register_media_link_consumer(broker, bot)

app = FastStream(broker)