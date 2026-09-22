from collections.abc import Awaitable, Callable
from typing import Protocol

from ..models.request import HttpRequest
from ..models.response import HttpResponse


class HttpMiddleware(Protocol):
    """
    Purpose:
        Define the contract for HTTP middleware.
    Ingress:
        : HttpRequest
        : Next middleware handler
    Egress:
        : HttpResponse
    """

    async def __call__(
        self,
        request: HttpRequest,
        call_next: Callable[[HttpRequest], Awaitable[HttpResponse]],
    ) -> HttpResponse:
        ...