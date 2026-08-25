from collections.abc import Mapping
from enum import StrEnum
from types import MappingProxyType
from typing import Final

from pydantic import Field, SecretStr, model_validator

from patient_service.main.config.base import BaseConfig


class DatabaseDriver(StrEnum):
    SQLITE = "sqlite"
    POSTGRESQL = "postgresql"


_DSN_TEMPLATES: Final[Mapping[DatabaseDriver, str]] = MappingProxyType(
    {
        DatabaseDriver.SQLITE: "{driver}:///{db_path}",
        DatabaseDriver.POSTGRESQL: "{driver}://{username}:{password}@{host}:{port}/{db_name}",
    }
)


class DatabaseConfig(BaseConfig):
    driver: str = "postgresql+psycopg"

    host: str = Field(default="patient-db", validation_alias="PATIENT_DB_HOST")
    port: int = Field(default=5432, validation_alias="PATIENT_DB_PORT")
    db_name: str = Field(default="patient-db", validation_alias="PATIENT_DB_NAME")
    username: str = Field(default="postgres", validation_alias="PATIENT_DB_USERNAME")
    password: SecretStr = Field(
        default=SecretStr("postgres"), validation_alias="PATIENT_DB_PASSWORD"
    )

    db_path: str = "data/patient-db.sqlite"

    @property
    def dsn(self) -> str:
        template: str = _DSN_TEMPLATES[self._scheme]
        return template.format(
            driver=self.driver,
            host=self.host,
            port=self.port,
            db_name=self.db_name,
            username=self.username,
            password=self.password.get_secret_value(),
            db_path=self.db_path,
        )

    @property
    def _scheme(self) -> DatabaseDriver:
        return DatabaseDriver(self.driver.partition("+")[0])

    @model_validator(mode="after")
    def _validate_driver(self) -> "DatabaseConfig":
        scheme: str = self.driver.partition("+")[0]
        if scheme not in set(DatabaseDriver):
            raise ValueError(
                f"Unsupported DatabaseConfig.driver: {self.driver!r}; "
                f"expected one of {sorted(DatabaseDriver)} (optionally with '+dbapi')"
            )
        return self
