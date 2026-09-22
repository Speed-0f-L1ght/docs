import pytest

from utils.deep_link_parser import DeepLinkParser, DeepLinkType


@pytest.fixture
def parser() -> DeepLinkParser:
    return DeepLinkParser()


def test_valid_registration_deep_link_is_parsed(parser: DeepLinkParser):
    # Arrange
    text = "reg_token123_vk"

    # Act
    result = parser.parse(text)

    # Assert
    assert result.type == DeepLinkType.REGISTRATION
    assert result.token == "token123"
    assert result.media == "vk"


def test_unknown_deep_link_is_rejected(parser: DeepLinkParser):
    # Arrange
    text = "unknown_payload"

    # Act
    result = parser.parse(text)

    # Assert
    assert result.type == DeepLinkType.UNKNOWN
    assert result.token is None
    assert result.media is None


def test_empty_deep_link_is_rejected(parser: DeepLinkParser):
    # Arrange
    text = ""

    # Act
    result = parser.parse(text)

    # Assert
    assert result.type == DeepLinkType.UNKNOWN
    assert result.token is None
    assert result.media is None


def test_none_deep_link_is_rejected(parser: DeepLinkParser):
    # Arrange
    text = None

    # Act
    result = parser.parse(text)

    # Assert
    assert result.type == DeepLinkType.UNKNOWN
    assert result.token is None
    assert result.media is None


@pytest.mark.parametrize(
    "text",
    [
        "reg_token",
        "reg_token_",
        "reg__vk_extra",
    ],
)
def test_invalid_registration_deep_link_is_rejected(
    parser: DeepLinkParser,
    text: str,
):
    # Act
    result = parser.parse(text)

    # Assert
    assert result.type == DeepLinkType.UNKNOWN
