from collections.abc import Awaitable, Callable

from ..models.request import HttpRequest
from ..models.response import HttpResponse
from ..retry import HttpRetryExecutor, RetryPolicy


class RetryMiddleware:
    """
    Purpose:
        Apply retry policy to HTTP request execution.
    Ingress:
        : HttpRequest
        : Next middleware handler
        : Retry policy
    Egress:
        : HttpResponse
        : Original HTTP exception after retries are exhausted.
    """

    def __init__(self, *, policy: RetryPolicy | None = None) -> None:
        """
        Purpose:
            Initialize retry middleware.
        Ingress:
            : Optional retry policy
        Egress:
            : Configured retry middleware.
        """

        self._policy = policy or RetryPolicy()
        self._executor = HttpRetryExecutor(self._policy)


    async def __call__(
        self,
        request: HttpRequest,
        call_next: Callable[[HttpRequest], Awaitable[HttpResponse]]) -> HttpResponse:
        """
        Purpose:
            Execute the request according to retry policy.
        Ingress:
            : HttpRequest
            : Next middleware handler
        Egress:
            : HttpResponse
            : HTTP exception after retry exhaustion.
        """

        if not self._policy.allows(request.method):
            return await call_next(request)

        return await self._executor.execute(lambda: call_next(request))