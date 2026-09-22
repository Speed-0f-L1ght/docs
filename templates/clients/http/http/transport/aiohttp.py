import asyncio
from collections.abc import Mapping

import templates.clients.http.http.transport.aiohttp as aiohttp

from ..exceptions import (
    HttpConnectionError,
    HttpTimeoutError,
)
from ..models.request import HttpRequest
from ..models.response import HttpResponse
from ..timeout import HttpTimeout


class AioHttpTransport:
    """
    Purpose:
        Provide an aiohttp-based HTTP transport.
    Ingress:
        : HttpRequest
        : Transport configuration
    Egress:
        : HttpResponse
        : Transport-independent HTTP exceptions.
    """

    def __init__(self, *,
        timeout: HttpTimeout | None = None,
        connector: aiohttp.BaseConnector | None = None,
    ) -> None:
        """
        Purpose:
            Initialize the aiohttp transport.
        Ingress:
            : Optional HTTP timeout
            : Optional aiohttp connector
        Egress:
            : Configured HTTP transport.
        """

        self._timeout = timeout
        self._connector = connector
        self._session: aiohttp.ClientSession | None = None


    @property
    def session(self) -> aiohttp.ClientSession:
        """
        Purpose:
            Expose the active aiohttp session.
        Ingress:
            : Open transport
        Egress:
            : Active aiohttp session.
        """

        if self._session is None or self._session.closed:
            raise RuntimeError("HTTP transport is not open.")

        return self._session


    def _build_timeout(self) -> aiohttp.ClientTimeout | None:
        """
        Purpose:
            Convert transport-independent timeout settings
            into aiohttp timeout configuration.
        Ingress:
            : HttpTimeout
        Egress:
            : aiohttp.ClientTimeout or None.
        """

        if self._timeout is None:
            return None

        return aiohttp.ClientTimeout(
            total=self._timeout.total,
            connect=self._timeout.connect,
            sock_read=self._timeout.read,
#            sock_write=self._timeout.write,
        )


    async def open(self) -> None:
        """
        Purpose:
            Open the aiohttp session.
        Ingress:
            : Transport configuration
        Egress:
            : Ready HTTP transport.
        """

        if self._session is not None and not self._session.closed:
            return

        self._session = aiohttp.ClientSession(
            timeout=self._build_timeout(), 
            connector=self._connector
        )


    async def close(self) -> None:
        """
        Purpose:
            Close the aiohttp session.
        Ingress:
            : Active aiohttp session
        Egress:
            : Closed HTTP transport.
        """

        if self._session is None:
            return

        if not self._session.closed:
            await self._session.close()

        self._session = None


    async def request(self, request: HttpRequest) -> HttpResponse:
        """
        Purpose:
            Execute an HTTP request through aiohttp.
        Ingress:
            : HttpRequest
        Egress:
            : HttpResponse
            : HttpConnectionError on connection failure
            : HttpTimeoutError on timeout.
        """

        try:
            async with self.session.request(
                method=request.method,
                url=request.url,
                headers=request.headers,
                params=request.params,
                json=request.json,
                data=request.content,
            ) as response:
                body = await response.read()

                headers: Mapping[str, str] = dict(response.headers)

                return HttpResponse(
                    status_code=response.status,
                    headers=headers,
                    body=body,
                    url=str(response.url),
                )

        except asyncio.TimeoutError as exc:
            raise HttpTimeoutError("HTTP request timed out.", url=request.url) from exc

        except aiohttp.ClientConnectionError as exc:
            raise HttpConnectionError("HTTP connection failed.", url=request.url) from exc