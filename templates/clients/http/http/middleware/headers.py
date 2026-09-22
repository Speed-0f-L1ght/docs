from dataclasses import dataclass
from collections.abc import Awaitable, Callable, Mapping

from ..models.request import HttpRequest
from ..models.response import HttpResponse


@dataclass(frozen=True, slots=True)
class HeadersMiddleware:
    """
    Purpose:
        Add default headers to outgoing HTTP requests.
    Ingress:
        : HttpRequest
        : Default headers
    Egress:
        : HttpResponse
    """

    headers: Mapping[str, str]

    async def __call__(
        self,
        request: HttpRequest,
        call_next: Callable[[HttpRequest], Awaitable[HttpResponse]],
    ) -> HttpResponse:
        """
        Purpose:
            Merge default headers with request-specific headers.
        Ingress:
            : HTTP request
            : Next middleware handler
        Egress:
            : HttpResponse
        """

        headers = {**self.headers, **request.headers}

        request_with_headers = HttpRequest(
            method=request.method,
            url=request.url,
            headers=headers,
            params=request.params,
            json=request.json,
            content=request.content,
        )

        return await call_next(request_with_headers)