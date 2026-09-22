from collections.abc import Awaitable, Callable, Sequence

from ..models.request import HttpRequest
from ..models.response import HttpResponse
from .base import HttpMiddleware
from ..transport.base import HttpTransport


class HttpMiddlewareChain:
    """
    Purpose:
        Compose HTTP middleware around a transport.
    Ingress:
        : HTTP transport
        : HTTP middleware sequence
    Egress:
        : Callable HTTP request pipeline.
    """

    def __init__(self, *,
        transport: HttpTransport,
        middleware: Sequence[HttpMiddleware] = (),
    ) -> None:
        """
        Purpose:
            Initialize the middleware chain.
        Ingress:
            : HTTP transport
            : Ordered middleware sequence
        Egress:
            : Configured HTTP middleware chain.
        """

        self._transport = transport
        self._middleware = tuple(middleware)


    async def request(self, request: HttpRequest) -> HttpResponse:
        """
        Purpose:
            Execute a request through the middleware chain.
        Ingress:
            : HttpRequest
        Egress:
            : HttpResponse
        """


        async def call_transport(current_request: HttpRequest) -> HttpResponse:
            return await self._transport.request(current_request)

        handler = call_transport

        for middleware in reversed(self._middleware):
            next_handler = handler

            async def handler(
                current_request: HttpRequest,
                middleware: HttpMiddleware = middleware,
                next_handler: Callable[[HttpRequest], Awaitable[HttpResponse]] = next_handler,
            ) -> HttpResponse:
                return await middleware(current_request, next_handler)

        return await handler(request)


    async def open(self) -> None:
        """
        Purpose:
            Open the underlying HTTP transport.
        Ingress:
            : Configured HTTP transport
        Egress:
            : Ready HTTP pipeline.
        """

        await self._transport.open()


    async def close(self) -> None:
        """
        Purpose:
            Close the underlying HTTP transport.
        Ingress:
            : Active HTTP pipeline
        Egress:
            : Closed HTTP pipeline.
        """

        await self._transport.close()