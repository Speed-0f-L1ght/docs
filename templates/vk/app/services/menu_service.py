from utils.logger import get_logger


logger = get_logger(__name__)


FAQ_URL = "https://help.gdlo.ru/"

GENERAL_MSG = """Я — виртуальный помощник сервиса Gideone.

Мои основные функции:

🔎 Предоставление информации о сервисе
📋 Служба поддержки
📩 Направление уведомлений и рекомендаций
"""

FAQ_MSG = f"""Перейдите по ссылке и задайте свой вопрос. Будем рады вам помочь!
{FAQ_URL}
"""

ABOUT_MSG = (
    "Gideone — современная система управления качеством работы персонала."
)


class MessageService:
    """Process incoming user messages."""

    def __init__(self, producer=None, redis=None):
        """Initialize the message service.

        Args:
            producer: Optional message producer.
            redis: Optional Redis client.
        """
        self.producer = producer
        self.redis = redis


    async def process(self, user_id: int, text: str) -> str:
        """Process a user message.

        Args:
            user_id: User identifier.
            text: Message text.

        Returns:
            Processed message text.
        """
        logger.info(
            "User message received",
            user_id=user_id,
            text=text[:200],
        )

        return text


class MenuService:
    """Provide text content for the VK bot menu."""

    def __init__(
        self,
        general_msg: str = GENERAL_MSG,
        faq_msg: str = FAQ_MSG,
        about_msg: str = ABOUT_MSG,
    ):
        """Initialize the menu service.

        Args:
            general_msg: Welcome message text.
            faq_msg: FAQ message text.
            about_msg: About service message text.
        """
        self.general_msg = general_msg
        self.faq_msg = faq_msg
        self.about_msg = about_msg


    def get_welcome_text(self, first_name: str | None = None) -> str:
        """Build a welcome message for a user.

        Args:
            first_name: Optional user's first name.

        Returns:
            Welcome message text.
        """
        name = first_name or "пользователь"

        return (
            f"Здравствуйте, {name}.\n\n"
            f"{self.general_msg}"
        )


    def get_faq_text(self) -> str:
        """Return the FAQ message text."""
        return self.faq_msg


    def get_about_text(self) -> str:
        """Return the service description."""
        return self.about_msg
