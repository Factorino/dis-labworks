from dishka import BaseScope, Provider, Scope, provide

from storage_service.application.interactors.delete_file import DeleteFile
from storage_service.application.interactors.get_file import GetFile
from storage_service.application.interactors.list_files import ListFiles
from storage_service.application.interactors.save_file import SaveFile
from storage_service.application.interfaces.file_storage import IFileStorage
from storage_service.domain.types import FileSize
from storage_service.main.config.storage import StorageConfig


class InteractorsProvider(Provider):
    scope: BaseScope | None = Scope.REQUEST

    @provide
    def save_file(self, file_storage: IFileStorage, config: StorageConfig) -> SaveFile:
        return SaveFile(file_storage, FileSize(config.max_file_size_bytes))

    @provide
    def get_file(self, file_storage: IFileStorage) -> GetFile:
        return GetFile(file_storage)

    @provide
    def list_files(self, file_storage: IFileStorage) -> ListFiles:
        return ListFiles(file_storage)

    @provide
    def delete_file(self, file_storage: IFileStorage) -> DeleteFile:
        return DeleteFile(file_storage)
