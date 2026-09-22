from typing import Protocol


class ObjectStorage(Protocol):
    """
    Purpose:
        Define the common object storage interface.
    Ingress:
        : Storage operation.
    Egress:
        : Storage result.
    """

    async def upload(self, key: str, data: bytes, content_type: str | None = None) -> str:
        ...


    async def download(self, key: str) -> bytes:
        ...


    async def delete(self, key: str) -> None:
        ...


    async def exists(self, key: str) -> bool:
        ...


    async def list_objects(self, prefix: str | None = None) -> list[str]:
        ...


    async def delete_prefix(self, prefix: str) -> list[str]:
        ...