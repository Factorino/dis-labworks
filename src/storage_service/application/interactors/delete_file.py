from typing import override

import structlog

from storage_service.application.dto.base import DTO
from storage_service.application.interfaces.file_storage import IFileStorage
from storage_service.application.interfaces.interactor import Interactor
from storage_service.domain.value_objects.file_name import FileName


_logger: structlog.stdlib.BoundLogger = structlog.stdlib.get_logger(__name__)


class DeleteFileRequest(DTO):
    name: str


class DeleteFile(Interactor[DeleteFileRequest, None]):
    def __init__(self, file_storage: IFileStorage) -> None:
        self._storage: IFileStorage = file_storage

    @override
    async def execute(self, request: DeleteFileRequest) -> None:
        await self._storage.delete(FileName(value=request.name))
        await _logger.ainfo("file.deleted", name=request.name)
