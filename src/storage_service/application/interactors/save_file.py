from typing import TYPE_CHECKING, override

import structlog

from storage_service.application.dto.base import DTO
from storage_service.application.dto.views.file import StoredFileView
from storage_service.application.errors.file import FileTooLargeError
from storage_service.application.interfaces.file_storage import IFileStorage
from storage_service.application.interfaces.interactor import Interactor
from storage_service.domain.types import FileContent, FileSize
from storage_service.domain.value_objects.file_name import FileName


if TYPE_CHECKING:
    from storage_service.domain.entities.stored_file import StoredFile


_logger: structlog.stdlib.BoundLogger = structlog.stdlib.get_logger(__name__)


class SaveFileRequest(DTO):
    name: str
    content: FileContent


class SaveFileResponse(DTO):
    file: StoredFileView


class SaveFile(Interactor[SaveFileRequest, SaveFileResponse]):
    def __init__(self, file_storage: IFileStorage, max_file_size: FileSize) -> None:
        self._storage: IFileStorage = file_storage
        self._max_file_size: FileSize = max_file_size

    @override
    async def execute(self, request: SaveFileRequest) -> SaveFileResponse:
        name = FileName(value=request.name)
        size: int = len(request.content)

        if size > self._max_file_size:
            raise FileTooLargeError(size=size, max_size=self._max_file_size)

        stored_file: StoredFile = await self._storage.save(name, request.content)
        await _logger.ainfo(
            "file.saved",
            name=str(stored_file.name),
            size=stored_file.size,
            content_type=stored_file.content_type,
        )

        return SaveFileResponse(file=StoredFileView.from_domain(stored_file))
