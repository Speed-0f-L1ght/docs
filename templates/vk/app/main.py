from dotenv import load_dotenv

from config.settings import load_settings
from core.bot import BotFactory
from handlers import get_routers
from transport.rabbitmq.broker import broker
from utils.logger import get_logger, setup_logging


logger = get_logger(__name__)


def main() -> None:
    """Initialize and run the VK bot."""

    load_dotenv()

    settings = load_settings()
    setup_logging(settings.log_level)

    logger.info(
        "VK bot process started",
        event_name="service.started",
        event_category="service",
        event_outcome="success",
    )

    factory = BotFactory(settings.bot_token)
    bot = factory.create()

    routers = get_routers()
    for router in routers:
        bot.labeler.load(router)

    logger.info(
        "VK bot routers loaded",
        event_name="service.ready",
        event_category="service",
        event_outcome="success",
        data={"routers_count": len(routers)},
    )

    bot.loop_wrapper.add_task(broker.start())

    logger.info(
        "VK bot is ready",
        event_name="service.ready",
        event_category="service",
        event_outcome="success",
    )

    bot.run_forever()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        logger.exception(
            "VK bot terminated with error",
            event_name="service.stopped",
            event_category="service",
            event_outcome="failure",
        )
        raise
