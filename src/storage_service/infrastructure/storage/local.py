from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar, override
from uuid import uuid4

import aiofiles
import aiofiles.os
import aiofiles.ospath

from storage_service.application.errors.base import NotFoundError
from storage_service.application.errors.file import StorageError
from storage_service.application.interfaces.file_storage import IFileStorage
from storage_service.domain.entities.stored_file import StoredFile
from storage_service.domain.errors.base import ValidationError
from storage_service.domain.types import FileContent, FileSize
from storage_service.domain.value_objects.file_name import FileName


if TYPE_CHECKING:
    import os


class LocalFileStorage(IFileStorage):
    _ENTITY: ClassVar[str] = "File"
    _TEMP_SUFFIX: ClassVar[str] = ".tmp"

    def __init__(self, root_path: Path) -> None:
        self._root: Path = root_path.resolve()

    @override
    async def save(self, name: FileName, content: FileContent) -> StoredFile:
        await self._ensure_root()

        path: Path = self._resolve(name)
        temp_path: Path = path.with_name(f"{path.name}.{uuid4().hex}{self._TEMP_SUFFIX}")

        try:
            async with aiofiles.open(temp_path, "wb") as file:
                await file.write(content)
            await aiofiles.os.replace(temp_path, path)
        except OSError as exc:
            await self._remove_quietly(temp_path)
            raise StorageError(operation="save", reason=str(exc)) from exc

        return await self.stat(name)

    @override
    async def read(self, name: FileName) -> FileContent:
        path: Path = self._resolve(name)

        try:
            async with aiofiles.open(path, "rb") as file:
                return FileContent(await file.read())
        except FileNotFoundError as exc:
            raise NotFoundError(entity=self._ENTITY, uid=str(name)) from exc
        except OSError as exc:
            raise StorageError(operation="read", reason=str(exc)) from exc

    @override
    async def stat(self, name: FileName) -> StoredFile:
        path: Path = self._resolve(name)

        try:
            stat_result: os.stat_result = await aiofiles.os.stat(path)
        except FileNotFoundError as exc:
            raise NotFoundError(entity=self._ENTITY, uid=str(name)) from exc
        except OSError as exc:
            raise StorageError(operation="stat", reason=str(exc)) from exc

        return StoredFile(
            id=name,
            size=FileSize(stat_result.st_size),
            content_type=name.content_type,
            created_at=datetime.fromtimestamp(stat_result.st_mtime, tz=UTC),
        )

    @override
    async def list(self) -> list[StoredFile]:
        await self._ensure_root()

        try:
            entries: list[str] = await aiofiles.os.listdir(self._root)
        except OSError as exc:
            raise StorageError(operation="list", reason=str(exc)) from exc

        stored_files: list[StoredFile] = []
        for entry in sorted(entries):
            name: FileName | None = self._parse_name(entry)
            if name is None or not await self.exists(name):
                continue
            stored_files.append(await self.stat(name))

        return stored_files

    @override
    async def delete(self, name: FileName) -> None:
        path: Path = self._resolve(name)

        try:
            await aiofiles.os.remove(path)
        except FileNotFoundError as exc:
            raise NotFoundError(entity=self._ENTITY, uid=str(name)) from exc
        except OSError as exc:
            raise StorageError(operation="delete", reason=str(exc)) from exc

    @override
    async def exists(self, name: FileName) -> bool:
        return await aiofiles.ospath.isfile(self._resolve(name))

    async def _ensure_root(self) -> None:
        try:
            await aiofiles.os.makedirs(self._root, exist_ok=True)
        except OSError as exc:
            raise StorageError(operation="ensure_root", reason=str(exc)) from exc

    def _resolve(self, name: FileName) -> Path:
        path: Path = (self._root / name.value).resolve()
        if path.parent != self._root:
            raise ValidationError(
                field="FileName",
                reason="must not point outside the storage root",
            )
        return path

    def _parse_name(self, entry: str) -> FileName | None:
        if entry.endswith(self._TEMP_SUFFIX):
            return None
        try:
            return FileName(value=entry)
        except ValidationError:
            return None

    async def _remove_quietly(self, path: Path) -> None:
        try:
            await aiofiles.os.remove(path)
        except OSError:
            return
