from typing import TYPE_CHECKING, override

from storage_service.application.dto.base import DTO
from storage_service.application.dto.views.file import StoredFileView
from storage_service.application.interfaces.file_storage import IFileStorage
from storage_service.application.interfaces.interactor import Interactor
from storage_service.domain.types import FileContent
from storage_service.domain.value_objects.file_name import FileName


if TYPE_CHECKING:
    from storage_service.domain.entities.stored_file import StoredFile


class GetFileRequest(DTO):
    name: str


class GetFileResponse(DTO):
    file: StoredFileView
    content: FileContent


class GetFile(Interactor[GetFileRequest, GetFileResponse]):
    def __init__(self, file_storage: IFileStorage) -> None:
        self._storage: IFileStorage = file_storage

    @override
    async def execute(self, request: GetFileRequest) -> GetFileResponse:
        name = FileName(value=request.name)
        stored_file: StoredFile = await self._storage.stat(name)
        content: FileContent = await self._storage.read(name)
        return GetFileResponse(file=StoredFileView.from_domain(stored_file), content=content)
