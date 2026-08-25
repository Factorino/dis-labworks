from pathlib import Path
from typing import ClassVar

from pydantic import Field

from storage_service.main.config.base import BaseConfig


class StorageConfig(BaseConfig):
    _BYTES_IN_MEGABYTE: ClassVar[int] = 1024 * 1024

    root_path: Path = Field(default=Path("data/storage"), validation_alias="STORAGE_ROOT_PATH")
    max_file_size_mb: int = Field(default=16, validation_alias="STORAGE_MAX_FILE_SIZE_MB")

    @property
    def max_file_size_bytes(self) -> int:
        return self.max_file_size_mb * self._BYTES_IN_MEGABYTE
