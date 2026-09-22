from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import aioboto3
from types_aiobotocore_s3 import S3Client

from .config import S3Config


class S3ClientFactory:
    """
    Purpose:
        Create configured S3-compatible clients.
    Ingress:
        : S3Config.
    Egress:
        : Async S3 client context.
    """

    def __init__(self, settings: S3Config) -> None:
        self.settings = settings
        self.session = aioboto3.Session()


    @asynccontextmanager
    async def client(self) -> AsyncGenerator[S3Client, None]:
        async with self.session.client(
            "s3",
            **self.settings.to_boto_kwargs(),
            config=self.settings.boto_config(),
        ) as client:
            yield client