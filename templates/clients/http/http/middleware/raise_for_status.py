from collections.abc import Awaitable, Callable

from ..models.request import HttpRequest
from ..models.response import HttpResponse


class RaiseForStatusMiddleware:
    """
    Purpose:
        Convert unsuccessful HTTP responses into
        transport-independent HTTP exceptions.
    Ingress:
        : HttpRequest
        : HttpResponse
    Egress:
        : Successful HttpResponse
        : HttpResponseError for unsuccessful responses.
    """

    async def __call__(
        self,
        request: HttpRequest,
        call_next: Callable[[HttpRequest], Awaitable[HttpResponse]]) -> HttpResponse:
        """
        Purpose:
            Validate the HTTP response status.
        Ingress:
            : HTTP request
            : Next middleware handler
        Egress:
            : Validated HttpResponse
            : HttpResponseError on HTTP failure.
        """

        response = await call_next(request)
        response.raise_for_status()

        return response