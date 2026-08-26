from dishka import BaseScope, Provider, Scope, from_context
from dishka.dependency_source import CompositeDependencySource

from gateway_service.main.config.api import APIConfig
from gateway_service.main.config.auth import AuthConfig
from gateway_service.main.config.clients import ClientsConfig
from gateway_service.main.config.config import Config
from gateway_service.main.config.tracing import TracingConfig


class ConfigProvider(Provider):
    scope: BaseScope | None = Scope.APP

    configs: CompositeDependencySource = (
        from_context(Config)
        + from_context(APIConfig)
        + from_context(TracingConfig)
        + from_context(ClientsConfig)
        + from_context(AuthConfig)
    )
