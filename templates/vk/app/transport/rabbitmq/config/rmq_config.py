from functools import cached_property
from urllib.parse import quote

from pydantic_settings import BaseSettings, SettingsConfigDict


class RabbitMQConfig(BaseSettings):
    """RabbitMQ connection configuration."""

    default_user: str
    default_pass: str
    host: str
    port: int

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="RABBITMQ_",
        extra="ignore",
    )

    @cached_property
    def connection_url(self) -> str:
        """Build the RabbitMQ AMQP connection URL.

        Returns:
            URL with URL-encoded credentials and configured host and port.
        """
        user = quote(self.default_user, safe="")
        password = quote(self.default_pass, safe="")

        return (
            f"amqp://{user}:{password}"
            f"@{self.host}:{self.port}/"
        )


RABBITMQ_CONFIG = RabbitMQConfig()
