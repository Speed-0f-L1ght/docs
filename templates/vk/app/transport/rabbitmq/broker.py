from faststream.rabbit import RabbitBroker

from transport.rabbitmq.config.rmq_config import RABBITMQ_CONFIG


def create_broker(connection_url: str | None = None) -> RabbitBroker:
    """Create a RabbitMQ broker.

    Args:
        connection_url: Optional RabbitMQ connection URL. If omitted,
            the configured default connection URL is used.

    Returns:
        Configured RabbitMQ broker instance.
    """
    return RabbitBroker(
        connection_url or RABBITMQ_CONFIG.connection_url,
    )


broker = create_broker()