from functools import lru_cache
import os
from typing import Any, Final, override

from dotenv import dotenv_values
from pydantic import AliasChoices, AliasPath, BaseModel, Field
from pydantic.fields import FieldInfo
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    TomlConfigSettingsSource,
)

from patient_service.main.config.api import APIConfig
from patient_service.main.config.auth import AuthConfig
from patient_service.main.config.base import BaseConfig
from patient_service.main.config.clients import ClientsConfig
from patient_service.main.config.database import DatabaseConfig
from patient_service.main.config.logging import LoggingConfig
from patient_service.main.config.sorting import SortingConfig
from patient_service.main.config.tracing import TracingConfig


DEFAULT_CONFIG_PATH: Final[str] = "./.config/patient-configs.toml"
DEFAULT_ENV_PATH: Final[str] = "./.config/.env"


class _AliasEnvSource(PydanticBaseSettingsSource):
    def __init__(self, settings_cls: type[BaseSettings], env_path: str) -> None:
        super().__init__(settings_cls)
        self._env_values: dict[str, str | None] = {**dotenv_values(env_path), **os.environ}

    @override
    def get_field_value(self, field: FieldInfo, field_name: str) -> tuple[Any, str, bool]:
        return None, field_name, False

    @override
    def __call__(self) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for field_name, field in self.settings_cls.model_fields.items():
            annotation: type[Any] | None = field.annotation
            if isinstance(annotation, type) and issubclass(annotation, BaseModel):
                nested: dict[str, Any] = self._collect(annotation)
                if nested:
                    result[field_name] = nested
        return result

    def _collect(self, model: type[BaseModel]) -> dict[str, Any]:
        values: dict[str, Any] = {}
        for field_name, field in model.model_fields.items():
            alias: str | AliasPath | AliasChoices | None = field.validation_alias
            if isinstance(alias, str):
                raw: str | None = self._env_values.get(alias)
                if raw is not None:
                    values[field_name] = raw
        return values


class Config(BaseConfig):
    api: APIConfig = Field(default_factory=APIConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    tracing: TracingConfig = Field(default_factory=TracingConfig)
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    clients: ClientsConfig = Field(default_factory=ClientsConfig)
    auth: AuthConfig = Field(default_factory=AuthConfig)
    sorting: SortingConfig = Field(default_factory=SortingConfig)

    @classmethod
    @override
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        env_path: str = os.getenv("ENV_PATH", DEFAULT_ENV_PATH)
        config_path: str = os.getenv("CONFIG_PATH", DEFAULT_CONFIG_PATH)
        return (
            init_settings,
            _AliasEnvSource(settings_cls, env_path),
            TomlConfigSettingsSource(settings_cls, toml_file=config_path),
        )


@lru_cache
def load_config() -> Config:
    return Config()
