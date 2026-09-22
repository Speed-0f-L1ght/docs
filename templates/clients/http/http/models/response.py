import json
from collections.abc import Mapping
from dataclasses import dataclass
from http import HTTPStatus
from typing import Any

from ..exceptions import (
    HttpBadRequestError,
    HttpForbiddenError,
    HttpNotFoundError,
    HttpRateLimitError,
    HttpResponseError,
    HttpServerError,
    HttpUnauthorizedError,
)


@dataclass(frozen=True, slots=True)
class HttpResponse:
    """
    Purpose:
        Represent an HTTP response independently
        from a concrete HTTP implementation.
    Ingress:
        : Status code
        : Response headers
        : Raw response body
        : Request URL
    Egress:
        : Stable response contract for the HTTP client.
    """

    status_code: int
    headers: Mapping[str, str]
    body: bytes
    url: str


    @property
    def text(self) -> str:
        """
        Purpose:
            Decode response body as text.
        Ingress:
            : Raw response bytes
        Egress:
            : Response body as string.
        """

        return self.body.decode("utf-8")


    def json(self) -> Any:
        """
        Purpose:
            Decode response body as JSON.
        Ingress:
            : Raw response bytes
        Egress:
            : Python representation of JSON payload.
        """

        return json.loads(self.body)


    def _retry_after(self) -> float | None:
        """
        Purpose:
            Parse the Retry-After response header.
        Ingress:
            : HTTP response headers
        Egress:
            : Retry delay in seconds or None.
        """

        value = self.headers.get("Retry-After")

        if value is None:
            return None

        try:
            return float(value)
        except ValueError:
            return None


    def raise_for_status(self) -> None:
        """
        Purpose:
            Raise a transport-independent exception
            for unsuccessful HTTP responses.
        Ingress:
            : HTTP response status
        Egress:
            : No result for successful response
            : HttpResponseError for unsuccessful response.
        """

        if self.status_code < HTTPStatus.BAD_REQUEST:
            return

        error_type = {
            HTTPStatus.BAD_REQUEST: HttpBadRequestError,
            HTTPStatus.UNAUTHORIZED: HttpUnauthorizedError,
            HTTPStatus.FORBIDDEN: HttpForbiddenError,
            HTTPStatus.NOT_FOUND: HttpNotFoundError,
            HTTPStatus.TOO_MANY_REQUESTS: HttpRateLimitError,
        }.get(self.status_code)

        if error_type is None and self.status_code >= HTTPStatus.INTERNAL_SERVER_ERROR:
            error_type = HttpServerError

        if error_type is None:
            error_type = HttpResponseError

        kwargs = {
            "status_code": self.status_code,
            "url": self.url,
            "response_body": self.body,
        }

        if self.status_code == HTTPStatus.TOO_MANY_REQUESTS:
            raise HttpRateLimitError(
                f"HTTP request failed with status {self.status_code}",
                retry_after=self._retry_after(),
                **kwargs,
            )

        raise error_type(
            f"HTTP request failed with status {self.status_code}",
            **kwargs,
        )