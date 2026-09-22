import logging

from botocore.exceptions import ClientError

from core.data.domain.storage.interfaces import ObjectStorage

from .client import S3ClientFactory


logger = logging.getLogger(__name__)


class S3Storage(ObjectStorage):
    """
    Purpose:
        Provide a universal S3-compatible object storage implementation.
    Ingress:
        : Object storage operations.
    Egress:
        : Stored object data or operation result.
    """

    def __init__(self, client_factory: S3ClientFactory) -> None:
        self.client_factory = client_factory
        self.bucket = client_factory.settings.bucket

    async def upload(self, key: str, data: bytes, content_type: str | None = None) -> str:
        async with self.client_factory.client() as client:
            kwargs = {
                "Bucket": self.bucket,
                "Key": key,
                "Body": data,
            }

            if content_type is not None:
                kwargs["ContentType"] = content_type

            await client.put_object(**kwargs)

        logger.info(
            "S3 upload completed",
            extra={
                "bucket": self.bucket,
                "key": key,
                "size": len(data),
                "content_type": content_type,
            },
        )

        return f"s3://{self.bucket}/{key}"


    async def download(self, key: str) -> bytes:
        async with self.client_factory.client() as client:
            response = await client.get_object(Bucket=self.bucket, Key=key)

            logger.info(
                "S3 download started",
                extra={
                    "bucket": self.bucket,
                    "key": key,
                    "content_length": response.get("ContentLength"),
                    "content_type": response.get("ContentType"),
                    "etag": response.get("ETag"),
                },
            )

            async with response["Body"] as stream:
                data = await stream.read()

        logger.info(
            "S3 download completed",
            extra={
                "bucket": self.bucket,
                "key": key,
                "expected_size": response.get("ContentLength"),
                "actual_size": len(data),
            },
        )

        return data


    async def delete(self, key: str) -> None:
        async with self.client_factory.client() as client:
            await client.delete_object(Bucket=self.bucket, Key=key)

        logger.info(
            "S3 object deleted",
            extra={"bucket": self.bucket, "key": key},
        )


    async def exists(self, key: str) -> bool:
        async with self.client_factory.client() as client:
            try:
                await client.head_object(Bucket=self.bucket, Key=key)
                return True

            except ClientError as exc:
                error_code = exc.response["Error"]["Code"]

                if error_code in ("404", "NoSuchKey", "NotFound"):
                    return False

                raise


    async def list_objects(self, prefix: str | None = None) -> list[str]:
        objects: list[str] = []

        async with self.client_factory.client() as client:
            paginator = client.get_paginator("list_objects_v2")

            async for page in paginator.paginate(
                Bucket=self.bucket,
                Prefix=prefix or "",
            ):
                for item in page.get("Contents", []):
                    objects.append(item["Key"])

        logger.info(
            "S3 objects listed",
            extra={
                "bucket": self.bucket,
                "prefix": prefix,
                "count": len(objects),
            },
        )

        return objects


    async def delete_prefix(self, prefix: str) -> list[str]:
        deleted: list[str] = []

        async with self.client_factory.client() as client:
            paginator = client.get_paginator("list_objects_v2")

            async for page in paginator.paginate(
                Bucket=self.bucket,
                Prefix=prefix,
            ):
                for item in page.get("Contents", []):
                    key = item["Key"]

                    await client.delete_object(Bucket=self.bucket, Key=key)

                    deleted.append(key)

        logger.info(
            "S3 prefix deleted",
            extra={
                "bucket": self.bucket,
                "prefix": prefix,
                "count": len(deleted),
            },
        )

        return deleted
