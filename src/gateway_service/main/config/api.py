from enum import StrEnum

from pydantic import Field

from gateway_service.main.config.base import BaseConfig


class Environment(StrEnum):
    DEV = "development"
    PROD = "production"
    TEST = "testing"


class CORSConfig(BaseConfig):
    allow_origins: list[str] = Field(default_factory=lambda: ["*"])
    allow_credentials: bool = False
    allow_methods: list[str] = Field(default_factory=lambda: ["*"])
    allow_headers: list[str] = Field(default_factory=lambda: ["*"])
    max_age: int = 600


class APIConfig(BaseConfig):
    host: str = "0.0.0.0"  # noqa: S104
    port: int = Field(default=8080, validation_alias="GATEWAY_API_PORT")
    workers: int = 1
    debug: bool = False
    environment: Environment = Environment.DEV
    cors: CORSConfig = Field(default_factory=CORSConfig)
