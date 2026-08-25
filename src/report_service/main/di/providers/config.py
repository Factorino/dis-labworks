from dishka import BaseScope, Provider, Scope, from_context
from dishka.dependency_source import CompositeDependencySource

from report_service.main.config.api import APIConfig
from report_service.main.config.config import Config
from report_service.main.config.database import DatabaseConfig


class ConfigProvider(Provider):
    scope: BaseScope | None = Scope.APP

    configs: CompositeDependencySource = (
        from_context(Config) + from_context(APIConfig) + from_context(DatabaseConfig)
    )
