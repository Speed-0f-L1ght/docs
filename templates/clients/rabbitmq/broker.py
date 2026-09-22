from faststream.rabbit import RabbitBroker

from transport.rabbitmq.config.rmq_config import RABBITMQ_CONFIG


def create_broker(connection_url: str | None = None) -> RabbitBroker:
    return RabbitBroker(
        connection_url or RABBITMQ_CONFIG.connection_url,
    )


broker = create_broker()