from abc import abstractmethod
from typing import Protocol

from storage_service.domain.entities.stored_file import StoredFile
from storage_service.domain.types import FileContent
from storage_service.domain.value_objects.file_name import FileName


class IFileStorage(Protocol):
    @abstractmethod
    async def save(self, name: FileName, content: FileContent) -> StoredFile: ...

    @abstractmethod
    async def read(self, name: FileName) -> FileContent: ...

    @abstractmethod
    async def stat(self, name: FileName) -> StoredFile: ...

    @abstractmethod
    async def list(self) -> list[StoredFile]: ...

    @abstractmethod
    async def delete(self, name: FileName) -> None: ...

    @abstractmethod
    async def exists(self, name: FileName) -> bool: ...
