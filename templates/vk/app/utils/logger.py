import logging
import os
import socket
import sys

import structlog


SERVICE_NAME = os.getenv("SERVICE_NAME", "vk_bot")
SERVICE_TYPE = os.getenv("SERVICE_TYPE", "messenger")
SERVICE_VERSION = os.getenv("SERVICE_VERSION", "1.0")
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
CONTAINER_ID = os.getenv("HOSTNAME")

HOST_NAME = os.getenv("SERVER_NAME" , "timeweb")


def setup_logging(level: str = "INFO") -> None:
    log_level = getattr(logging, level.upper(), logging.INFO)

    timestamper = structlog.processors.TimeStamper(
        fmt="iso",
        utc=True,
    )

    formatter = structlog.stdlib.ProcessorFormatter(
        processor=structlog.processors.JSONRenderer(),
        foreign_pre_chain=[
            structlog.stdlib.add_log_level,
            timestamper,
        ],
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(log_level)

    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_log_level,
            timestamper,

            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,

            add_service_context,

            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.make_filtering_bound_logger(log_level),
        cache_logger_on_first_use=True,
    )

    logging.getLogger("asyncio").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("vk").setLevel(logging.INFO)


def add_service_context(_, __, event_dict):
    event_dict["service"] = {
        "namespace": "gideone",
        "name": SERVICE_NAME,
        "type": SERVICE_TYPE,
        "version": SERVICE_VERSION,
        "instance": CONTAINER_ID,
    }

    event_dict["host"] = {
        "name": HOST_NAME,
    }

    event_dict["runtime"] = {
        "environment": ENVIRONMENT,
        "orchestrator": "docker",
        "container_id": CONTAINER_ID,
    }

    return event_dict


def get_logger(name: str | None = None):
    return structlog.get_logger(name)