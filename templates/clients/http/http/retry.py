import asyncio

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import TypeVar

from .exceptions import (
    HttpConnectionError,
    HttpRateLimitError,
    HttpServerError,
    HttpTimeoutError,
)

T = TypeVar("T")


@dataclass(frozen=True, slots=True)
class RetryPolicy:
    """
    Purpose:
        Define HTTP retry behavior independently
        from request execution.
    Ingress:
        : Maximum retry attempts
        : Initial retry delay
        : Maximum retry delay
        : Backoff multiplier
        : Retryable HTTP methods
    Egress:
        : Immutable retry policy.
    """

    attempts: int = 3
    initial_delay: float = 0.5
    max_delay: float = 10.0
    multiplier: float = 2.0
    methods: frozenset[str] = frozenset({"GET", "HEAD", "OPTIONS", "PUT", "DELETE"})


    def allows(self, method: str) -> bool:
        """
        Purpose:
            Determine whether a request method may be retried.
        Ingress:
            : HTTP method
        Egress:
            : True when retry is allowed.
        """

        return method.upper() in self.methods

    def delay(self, attempt: int) -> float:
        """
        Purpose:
            Calculate delay before the next retry.
        Ingress:
            : Retry attempt number
        Egress:
            : Retry delay in seconds.
        """

        return min(
            self.initial_delay * self.multiplier ** attempt,
            self.max_delay,
        )


class HttpRetryExecutor:
    """
    Purpose:
        Execute HTTP operations according to
        a retry policy.
    Ingress:
        : Async HTTP operation
        : Retry policy
    Egress:
        : Successful operation result
        : Original HTTP exception after retries are exhausted.
    """

    _retryable_exceptions = (
        HttpConnectionError,
        HttpTimeoutError,
        HttpServerError,
        HttpRateLimitError,
    )


    def __init__(self, policy: RetryPolicy | None = None) -> None:
        """
        Purpose:
            Initialize the retry executor.
        Ingress:
            : Optional retry policy
        Egress:
            : Configured retry executor.
        """

        self._policy = policy or RetryPolicy()


    async def execute(self, operation: Callable[[], Awaitable[T]]) -> T:
        """
        Purpose:
            Execute an async operation with retries.
        Ingress:
            : Async operation
        Egress:
            : Operation result
            : Original exception when retries are exhausted.
        """

        for attempt in range(self._policy.attempts):
            try:
                return await operation()

            except self._retryable_exceptions as exc:
                if isinstance(exc, HttpRateLimitError):
                    retry_after = exc.retry_after

                    if retry_after is not None:
                        delay = min(
                            retry_after,
                            self._policy.max_delay,
                        )
                    else:
                        delay = self._policy.delay(attempt)

                else:
                    delay = self._policy.delay(attempt)

                if attempt + 1 >= self._policy.attempts:
                    raise

                await asyncio.sleep(delay)

        raise RuntimeError("Retry executor reached an invalid state.")