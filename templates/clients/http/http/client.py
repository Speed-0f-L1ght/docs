from collections.abc import Mapping, Sequence
from typing import Any

from .middleware.base import HttpMiddleware
from .middleware.chain import HttpMiddlewareChain
from .models.request import HttpRequest
from .models.response import HttpResponse
from .transport.base import HttpTransport
from .utils.url import resolve_url


class HttpClient:
    """
    Purpose:
        Provide a reusable high-level HTTP client.
    Ingress:
        : HttpTransport
        : Base URL
        : Default headers
        : HTTP middleware
    Egress:
        : HttpResponse
    """

    def __init__(self, *,
        transport: HttpTransport,
        base_url: str,
        headers: Mapping[str, str] | None = None,
        middleware: Sequence[HttpMiddleware] = (),
    ) -> None:
        """
        Purpose:
            Initialize the HTTP client.
        Ingress:
            : HTTP transport
            : Base service URL
            : Optional default headers
            : HTTP middleware
        Egress:
            : Configured HTTP client.
        """

        self._base_url = base_url.rstrip("/") + "/"

        self._middleware = HttpMiddlewareChain(transport=transport, middleware=middleware)
        self._headers = dict(headers or {})


    @property
    def base_url(self) -> str:
        """
        Purpose:
            Expose configured base URL.
        Ingress:
            : Client configuration
        Egress:
            : Normalized base URL.
        """

        return self._base_url


    async def open(self) -> None:
        """
        Purpose:
            Open the underlying HTTP transport.
        Ingress:
            : Configured transport
        Egress:
            : Ready HTTP client.
        """

        await self._middleware.open()


    async def close(self) -> None:
        """
        Purpose:
            Close the underlying HTTP transport.
        Ingress:
            : Active transport
        Egress:
            : Closed HTTP client.
        """

        await self._middleware.close()


    async def request(self, method: str, path: str, *,
        headers: Mapping[str, str] | None = None,
        params: Mapping[str, Any] | None = None,
        json: Any | None = None,
        content: bytes | None = None,
    ) -> HttpResponse:
        """
        Purpose:
            Execute an HTTP request.
        Ingress:
            : HTTP method
            : Request path or absolute URL
            : Optional request headers
            : Optional query parameters
            : Optional JSON payload
            : Optional raw body
        Egress:
            : HttpResponse
        """

        request = HttpRequest(
            method=method.upper(),
            url=resolve_url(self._base_url, path),
            headers={**self._headers, **(headers or {})},
            params=params or {},
            json=json,
            content=content,
        )

        return await self._middleware.request(request)


    async def get(self, path: str, *,
        headers: Mapping[str, str] | None = None,
        params: Mapping[str, Any] | None = None,
    ) -> HttpResponse:
        """
        Purpose:
            Execute a GET request.
        Ingress:
            : Request path
            : Optional headers
            : Optional query parameters
        Egress:
            : HttpResponse
        """

        return await self.request(
            "GET",
            path,
            headers=headers,
            params=params,
        )


    async def post(self, path: str, *,
        headers: Mapping[str, str] | None = None,
        params: Mapping[str, Any] | None = None,
        json: Any | None = None,
        content: bytes | None = None,
    ) -> HttpResponse:
        """
        Purpose:
            Execute a POST request.
        Ingress:
            : Request path
            : Optional headers
            : Optional query parameters
            : Optional JSON payload
            : Optional raw body
        Egress:
            : HttpResponse
        """

        return await self.request(
            "POST",
            path,
            headers=headers,
            params=params,
            json=json,
            content=content,
        )


    async def put( self, path: str, *,
        headers: Mapping[str, str] | None = None,
        params: Mapping[str, Any] | None = None,
        json: Any | None = None,
        content: bytes | None = None,
    ) -> HttpResponse:
        """
        Purpose:
            Execute a PUT request.
        Ingress:
            : Request path
            : Optional headers
            : Optional query parameters
            : Optional JSON payload
            : Optional raw body
        Egress:
            : HttpResponse
        """

        return await self.request(
            "PUT",
            path,
            headers=headers,
            params=params,
            json=json,
            content=content,
        )


    async def patch(self, path: str, *,
        headers: Mapping[str, str] | None = None,
        params: Mapping[str, Any] | None = None,
        json: Any | None = None,
        content: bytes | None = None,
    ) -> HttpResponse:
        """
        Purpose:
            Execute a PATCH request.
        Ingress:
            : Request path
            : Optional headers
            : Optional query parameters
            : Optional JSON payload
            : Optional raw body
        Egress:
            : HttpResponse
        """

        return await self.request(
            "PATCH",
            path,
            headers=headers,
            params=params,
            json=json,
            content=content,
        )


    async def delete(self, path: str, *,
        headers: Mapping[str, str] | None = None,
        params: Mapping[str, Any] | None = None,
        json: Any | None = None,
    ) -> HttpResponse:
        """
        Purpose:
            Execute a DELETE request.
        Ingress:
            : Request path
            : Optional headers
            : Optional query parameters
            : Optional JSON payload
        Egress:
            : HttpResponse
        """

        return await self.request(
            "DELETE",
            path,
            headers=headers,
            params=params,
            json=json,
        )


    async def __aenter__(self) -> "HttpClient":
        """
        Purpose:
            Open the HTTP client through async context manager.
        Ingress:
            : HTTP client
        Egress:
            : Open HTTP client.
        """

        await self.open()
        return self


    async def __aexit__(self, exc_type: type[BaseException] | None,
        exc_value: BaseException | None, traceback: object | None) -> None:
        """
        Purpose:
            Close the HTTP client through async context manager.
        Ingress:
            : Context manager exit state
        Egress:
            : Closed HTTP client.
        """

        await self.close()