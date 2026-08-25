from collections.abc import Mapping
from enum import StrEnum
from types import MappingProxyType
from typing import Final


class FileExtension(StrEnum):
    CSV = "csv"


class ContentType(StrEnum):
    CSV = "text/csv"


EXTENSION_CONTENT_TYPES: Final[Mapping[FileExtension, ContentType]] = MappingProxyType(
    {
        FileExtension.CSV: ContentType.CSV,
    }
)
