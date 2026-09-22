import os
from dataclasses import dataclass


@dataclass
class Settings:
    """Application configuration."""

    bot_token: str
    log_level: str


def load_settings() -> Settings:
    """Load application settings from environment variables."""
    return Settings(
        bot_token=os.getenv("BOT_TOKEN"),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
    )
