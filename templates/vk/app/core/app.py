from vkbottle import Bot

from utils.logger import get_logger


logger = get_logger(__name__)


class App:
    """Run and configure the VK bot application.

    Attributes:
        bot: VK bot instance.
        dp: Event dispatcher used to register and process handlers.
        routers: Collection of VK event routers.
    """

    def __init__(self, bot: Bot, dp, routers):
        """Initialize the VK bot application.

        Args:
            bot: VK bot instance.
            dp: Event dispatcher.
            routers: Collection of VK event routers.
        """
        self.bot = bot
        self.dp = dp
        self.routers = routers


    def setup(self):
        """Register application routers with the dispatcher."""
        self.dp.include_routers(*self.routers)

        logger.info(
            "Application routers loaded",
            event_name="service.ready",
            event_category="service",
            event_outcome="success",
            data={
                "routers_count": len(self.routers),
            },
        )


    async def run(self):
        """Start VK bot polling and keep it running.

        Raises:
            Exception: If VK bot polling fails.
        """
        logger.info(
            "VK bot polling starting",
            event_name="service.started",
            event_category="service",
            event_outcome="success",
        )

        await self.bot.delete_webhook()

        try:
            await self.dp.start_polling(self.bot)
        except Exception:
            logger.exception(
                "VK bot polling failed",
                event_name="service.stopped",
                event_category="service",
                event_outcome="failure",
            )
            raise
        finally:
            logger.info(
                "VK bot polling stopped",
                event_name="service.stopped",
                event_category="service",
                event_outcome="success",
            )
