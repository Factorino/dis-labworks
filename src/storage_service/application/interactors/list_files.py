from typing import TYPE_CHECKING, override

from storage_service.application.dto.base import DTO
from storage_service.application.dto.views.file import StoredFileView
from storage_service.application.interfaces.file_storage import IFileStorage
from storage_service.application.interfaces.interactor import Interactor


if TYPE_CHECKING:
    from storage_service.domain.entities.stored_file import StoredFile


class ListFilesResponse(DTO):
    files: list[StoredFileView]


class ListFiles(Interactor[None, ListFilesResponse]):
    def __init__(self, file_storage: IFileStorage) -> None:
        self._storage: IFileStorage = file_storage

    @override
    async def execute(self, request: None = None) -> ListFilesResponse:
        stored_files: list[StoredFile] = await self._storage.list()
        views: list[StoredFileView] = [
            StoredFileView.from_domain(stored_file) for stored_file in stored_files
        ]
        return ListFilesResponse(files=views)
