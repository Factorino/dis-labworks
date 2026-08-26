from dishka import AsyncContainer, Provider, make_async_container
from dishka.integrations.fastapi import FastapiProvider

from auth_service.main.config.api import APIConfig
from auth_service.main.config.config import Config
from auth_service.main.config.database import DatabaseConfig
from auth_service.main.config.jwt import JWTConfig
from auth_service.main.config.tracing import TracingConfig
from auth_service.main.di.providers.auth import AuthProvider
from auth_service.main.di.providers.config import ConfigProvider
from auth_service.main.di.providers.database import DatabaseProvider
from auth_service.main.di.providers.interactors import InteractorsProvider
from auth_service.main.di.providers.repositories import RepositoriesProvider
from auth_service.main.di.providers.tracing import TracingProvider


def create_container(config: Config) -> AsyncContainer:
    providers: list[Provider] = [
        FastapiProvider(),
        ConfigProvider(),
        TracingProvider(),
        DatabaseProvider(),
        RepositoriesProvider(),
        AuthProvider(),
        InteractorsProvider(),
    ]

    context: dict[type, object] = {
        Config: config,
        APIConfig: config.api,
        TracingConfig: config.tracing,
        DatabaseConfig: config.database,
        JWTConfig: config.jwt,
    }

    return make_async_container(*providers, context=context)
