from typing import Protocol

from ..models.request import HttpRequest
from ..models.response import HttpResponse


class HttpTransport(Protocol):
    """
    Purpose:
        Define the transport contract for HTTP communication.
    Ingress:
        : HttpRequest
        : Transport lifecycle commands
    Egress:
        : HttpResponse
        : Transport lifecycle state.
    """

    async def open(self) -> None:
        """
        Purpose:
            Open the HTTP transport.
        Ingress:
            : Transport configuration
        Egress:
            : Ready transport.
        """

        ...

    async def close(self) -> None:
        """
        Purpose:
            Close the HTTP transport.
        Ingress:
            : Active transport
        Egress:
            : Closed transport.
        """

        ...

    async def request(self, request: HttpRequest) -> HttpResponse:
        """
        Purpose:
            Execute an HTTP request.
        Ingress:
            : HttpRequest
        Egress:
            : HttpResponse
        """

        ...