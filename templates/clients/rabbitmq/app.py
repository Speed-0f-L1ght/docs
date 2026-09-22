from faststream import FastStream

from transport.rabbitmq.broker import broker
from transport.rabbitmq.consumers.max_message_consumer import handle_to_max_message
from transport.rabbitmq.consumers.media_link_consumer import handle_media_link_feedback


app = FastStream(broker)