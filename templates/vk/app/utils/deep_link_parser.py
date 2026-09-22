import structlog

from dataclasses import dataclass
from enum import Enum


logger = structlog.get_logger(__name__)


class DeepLinkType(str, Enum):
    REGISTRATION = "registration"
    UNKNOWN = "unknown"


@dataclass
class DeepLink:
    type: DeepLinkType
    token: str | None = None
    media: str | None = None


class DeepLinkParser:
    REG_PREFIX = "reg_"

    def parse(self, text: str | None) -> DeepLink:
        logger.info(
            "Deep link received",
            event_name="messenger.message.received",
            event_category="messaging",
            event_action="receive",
            event_outcome="success",
            data={
                "has_value": bool(text),
                "prefix": (
                    "registration"
                    if text and text.startswith(self.REG_PREFIX)
                    else "unknown"
                ),
            },
        )

        if not text:
            logger.warning(
                "Empty deep link",
                event_name="device.configuration.failed",
                event_category="configuration",
                event_outcome="failure",
                data={"reason": "empty_deep_link"},
            )

            return DeepLink(
                type=DeepLinkType.UNKNOWN,
            )

        if text.startswith(self.REG_PREFIX):
            return self._parse_registration(text)

        logger.warning(
            "Unknown deep link format",
            event_name="device.configuration.failed",
            event_category="configuration",
            event_outcome="failure",
            data={"reason": "unknown_deep_link_format"},
        )

        return DeepLink(
            type=DeepLinkType.UNKNOWN,
        )

    def _parse_registration(self, text: str) -> DeepLink:
        try:
            _, rest = text.split(self.REG_PREFIX, 1)
            token, media = rest.rsplit("_", 1)

            if not token or not media or token.startswith("_"):
                raise ValueError("Invalid registration deep link")

            logger.info(
                "Registration deep link parsed",
                event_name="messenger.deep_link.parsed",
                event_category="messaging",
                event_outcome="success",
                data={
                    "media": media,
                    "has_token": True,
                },
            )

            return DeepLink(
                type=DeepLinkType.REGISTRATION,
                token=token,
                media=media,
            )

        except Exception:
            logger.exception(
                "Invalid registration deep link",
                event_name="messenger.deep_link.invalid",
                event_category="messaging",
                event_outcome="failure",
            )

            return DeepLink(
                type=DeepLinkType.UNKNOWN,
            )
