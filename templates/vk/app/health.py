import asyncio

from dotenv import load_dotenv

from config.settings import load_settings
from transport.rabbitmq.broker import broker
from utils.logger import get_logger, setup_logging


logger = get_logger(__name__)


async def main() -> None:
    """Initialize logging and verify the RabbitMQ connection."""

    load_dotenv()

    settings = load_settings()
    setup_logging(settings.log_level)

    try:
        await broker.start()

        logger.info(
            "RabbitMQ connection established",
            event_name="dependency.connected",
            event_category="system",
            event_outcome="success",
            dependency={"name": "rabbitmq"},
            transport={"type": "rabbitmq"},
        )

    except Exception:
        logger.exception(
            "RabbitMQ connection failed",
            event_name="dependency.failed",
            event_category="system",
            event_outcome="failure",
            dependency={"name": "rabbitmq"},
            transport={"type": "rabbitmq"},
        )
        raise

    finally:
        await broker.close()


if __name__ == "__main__":
    asyncio.run(main())
