from typing import Any


class HttpError(Exception):
    """
    Purpose:
        Define the base exception for HTTP client errors.
    Ingress:
        : HTTP error context
    Egress:
        : Transport-independent HTTP exception.
    """

    __slots__ = ("status_code", "url", "response_body")

    def __init__(self, message: str, *,
        status_code: int | None = None,
        url: str | None = None,
        response_body: bytes | None = None,
    ) -> None:
        super().__init__(message)

        self.status_code = status_code
        self.url = url
        self.response_body = response_body


class HttpConnectionError(HttpError):
    """
    Purpose:
        Represent a failure to establish or maintain
        an HTTP connection.
    Ingress:
        : Connection failure
    Egress:
        : Transport-independent connection exception.
    """


class HttpTimeoutError(HttpError):
    """
    Purpose:
        Represent an HTTP operation timeout.
    Ingress:
        : Timeout context
    Egress:
        : Transport-independent timeout exception.
    """


class HttpResponseError(HttpError):
    """
    Purpose:
        Represent an unsuccessful HTTP response.
    Ingress:
        : HTTP status code
        : Response body
        : Response URL
    Egress:
        : Transport-independent response exception.
    """


class HttpBadRequestError(HttpResponseError):
    ...


class HttpUnauthorizedError(HttpResponseError):
    ...


class HttpForbiddenError(HttpResponseError):
    ...


class HttpNotFoundError(HttpResponseError):
    ...


class HttpServerError(HttpResponseError):
    ...


class HttpRateLimitError(HttpResponseError):
    """
    Purpose:
        Represent an HTTP 429 response.
    Ingress:
        : HTTP response
        : Optional retry delay
    Egress:
        : Rate limit exception.
    """

    __slots__ = ("retry_after")

    def __init__(self, message: str, *,
        retry_after: float | None = None,
        status_code: int | None = None,
        url: str | None = None,
        response_body: bytes | None = None,
    ) -> None:
        super().__init__(
            message,
            status_code=status_code,
            url=url,
            response_body=response_body,
        )

        self.retry_after = retry_after