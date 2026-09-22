import logging
from collections.abc import Awaitable, Callable
from time import monotonic

from ..models.request import HttpRequest
from ..models.response import HttpResponse


logger = logging.getLogger("gideone.http")


class LoggingMiddleware:
    """
    Purpose:
        Log outgoing HTTP requests and responses.
    Ingress:
        : HttpRequest
        : Next middleware handler
    Egress:
        : HttpResponse
        : Request and response log records.
    """


    async def __call__(
        self,
        request: HttpRequest,
        call_next: Callable[[HttpRequest], Awaitable[HttpResponse]]) -> HttpResponse:
        """
        Purpose:
            Execute and log an HTTP request.
        Ingress:
            : HttpRequest
            : Next middleware handler
        Egress:
            : HttpResponse
            : Request lifecycle log records.
        """

        started_at = monotonic()

        logger.info(
            "HTTP request started: method=%s url=%s",
            request.method,
            request.url,
        )

        try:
            response = await call_next(request)
        except Exception as exc:
            elapsed = monotonic() - started_at

            logger.exception(
                "HTTP request failed: "
                "method=%s url=%s duration=%.3fs error=%s",
                request.method,
                request.url,
                elapsed,
                exc,
            )

            raise

        elapsed = monotonic() - started_at

        logger.info(
            "HTTP request completed: "
            "method=%s url=%s status=%s duration=%.3fs",
            request.method,
            request.url,
            response.status_code,
            elapsed,
        )

        return response