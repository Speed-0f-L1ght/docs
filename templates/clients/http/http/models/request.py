from dataclasses import dataclass, field
from types import MappingProxyType
from collections.abc import Mapping
from typing import Any

from ..timeout import HttpTimeout


@dataclass(frozen=True, slots=True)
class HttpRequest:
    """
    Purpose:
        Represent one outgoing HTTP request independently
        from a concrete HTTP implementation.
    Ingress:
        : HTTP method
        : URL
        : Headers
        : Query parameters
        : JSON payload
        : Raw body
        : Timeout configuration
    Egress:
        : Stable request contract for transport implementations.
    """

    method: str
    url: str

    headers: Mapping[str, str] = field(default_factory=lambda: MappingProxyType({}))
    params: Mapping[str, Any] = field(default_factory=lambda: MappingProxyType({}))
    json: Any | None = None
    content: bytes | None = None
    timeout: HttpTimeout | None = None