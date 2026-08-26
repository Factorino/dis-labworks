from dishka import AsyncContainer, Provider, make_async_container
from dishka.integrations.fastapi import FastapiProvider

from patient_service.main.config.api import APIConfig
from patient_service.main.config.auth import AuthConfig
from patient_service.main.config.clients import ClientsConfig
from patient_service.main.config.config import Config
from patient_service.main.config.database import DatabaseConfig
from patient_service.main.config.sorting import SortingConfig
from patient_service.main.config.tracing import TracingConfig
from patient_service.main.di.providers.auth import AuthProvider
from patient_service.main.di.providers.clients import ClientsProvider
from patient_service.main.di.providers.config import ConfigProvider
from patient_service.main.di.providers.database import DatabaseProvider
from patient_service.main.di.providers.http_clients import HttpClientsProvider
from patient_service.main.di.providers.interactors import InteractorsProvider
from patient_service.main.di.providers.repositories import RepositoriesProvider
from patient_service.main.di.providers.sorting import SortingProvider
from patient_service.main.di.providers.tracing import TracingProvider


def create_container(config: Config) -> AsyncContainer:
    providers: list[Provider] = [
        FastapiProvider(),
        ConfigProvider(),
        TracingProvider(),
        DatabaseProvider(),
        InteractorsProvider(),
        RepositoriesProvider(),
        HttpClientsProvider(),
        ClientsProvider(),
        AuthProvider(),
        SortingProvider(),
    ]

    context: dict[type, object] = {
        Config: config,
        APIConfig: config.api,
        TracingConfig: config.tracing,
        DatabaseConfig: config.database,
        ClientsConfig: config.clients,
        AuthConfig: config.auth,
        SortingConfig: config.sorting,
    }

    return make_async_container(*providers, context=context)
