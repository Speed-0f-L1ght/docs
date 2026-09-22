import structlog

from vkbottle import Bot


logger = structlog.get_logger(__name__)


class BotFactory:
    """Create VK bot instances."""

    def __init__(self, token: str):
        """Initialize the bot factory.

        Args:
            token: VK bot authentication token.
        """
        self.token = token


    def create(self) -> Bot:
        """Create a VK bot instance."""
        bot = Bot(token=self.token)

        logger.info("VK Bot created")

        return bot
