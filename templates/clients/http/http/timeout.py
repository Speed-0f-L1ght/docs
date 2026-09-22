from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class HttpTimeout:
    """
    Purpose:
        Define transport-independent HTTP timeout settings.
    Ingress:
        : Total request timeout
        : Connection timeout
        : Socket read timeout
        : Socket write timeout
        : Connection pool timeout
    Egress:
        : Immutable HTTP timeout configuration.
    """

    total: float | None = 30.0
    connect: float | None = 10.0
    read: float | None = 30.0
    write: float | None = 30.0
    pool: float | None = 10.0