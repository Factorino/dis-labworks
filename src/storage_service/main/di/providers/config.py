from dishka import BaseScope, Provider, Scope, from_context
from dishka.dependency_source import CompositeDependencySource

from storage_service.main.config.api import APIConfig
from storage_service.main.config.broker import BrokerConfig
from storage_service.main.config.config import Config
from storage_service.main.config.storage import StorageConfig
from storage_service.main.config.tracing import TracingConfig


class ConfigProvider(Provider):
    scope: BaseScope | None = Scope.APP

    configs: CompositeDependencySource = (
        from_context(Config)
        + from_context(APIConfig)
        + from_context(TracingConfig)
        + from_context(StorageConfig)
        + from_context(BrokerConfig)
    )
