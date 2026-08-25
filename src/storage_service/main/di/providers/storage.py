from dishka import BaseScope, Provider, Scope, provide

from storage_service.application.interfaces.file_storage import IFileStorage
from storage_service.infrastructure.storage.local import LocalFileStorage
from storage_service.main.config.storage import StorageConfig


class StorageProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    def file_storage(self, config: StorageConfig) -> IFileStorage:
        return LocalFileStorage(config.root_path)
