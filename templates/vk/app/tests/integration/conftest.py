import pytest


@pytest.fixture
def rabbitmq_url() -> str:
    return "amqp://test:test@localhost:5673/"