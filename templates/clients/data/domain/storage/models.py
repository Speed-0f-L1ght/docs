from pydantic import BaseModel


class StorageObject(BaseModel):
    key: str
    content_type: str | None = None
    size: int | None = None


class ExtractedFile(BaseModel):
    name: str
    content: bytes
    content_type: str | None = None