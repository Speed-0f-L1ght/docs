from typing import Any

from botocore.config import Config
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class S3Config(BaseSettings):
    endpoint: str = Field(alias="S3_ENDPOINT")
    access_key: str = Field(alias="S3_ACCESS_KEY")
    secret_key: str = Field(alias="S3_SECRET_KEY")
    bucket: str = Field(alias="S3_BUCKET")

    region: str = Field(default="us-east-1", alias="S3_REGION")
    use_ssl: bool = Field(default=False, alias="S3_USE_SSL")
    addressing_style: str = Field(default="path", alias="S3_ADDRESSING_STYLE")
    signature_version: str = Field(default="s3v4", alias="S3_SIGNATURE_VERSION")

    model_config = SettingsConfigDict(env_prefix="", extra="ignore")


    def to_boto_kwargs(self) -> dict[str, Any]:
        return {
            "endpoint_url": self.endpoint,
            "aws_access_key_id": self.access_key,
            "aws_secret_access_key": self.secret_key,
            "region_name": self.region,
            "use_ssl": self.use_ssl,
        }


    def boto_config(self) -> Config:
        return Config(
            signature_version=self.signature_version,
            s3={"addressing_style": self.addressing_style},
        )