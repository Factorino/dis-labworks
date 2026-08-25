from dishka import AsyncContainer, Provider, make_async_container
from dishka.integrations.fastapi import FastapiProvider

from report_service.main.config.api import APIConfig
from report_service.main.config.clients import ClientsConfig
from report_service.main.config.config import Config
from report_service.main.config.database import DatabaseConfig
from report_service.main.config.tracing import TracingConfig
from report_service.main.di.providers.clients import ClientsProvider
from report_service.main.di.providers.config import ConfigProvider
from report_service.main.di.providers.database import DatabaseProvider
from report_service.main.di.providers.http_clients import HttpClientsProvider
from report_service.main.di.providers.interactors import InteractorsProvider
from report_service.main.di.providers.readers import ReadersProvider
from report_service.main.di.providers.serializers import SerializersProvider
from report_service.main.di.providers.tracing import TracingProvider


def create_container(config: Config) -> AsyncContainer:
    providers: list[Provider] = [
        FastapiProvider(),
        ConfigProvider(),
        TracingProvider(),
        DatabaseProvider(),
        ReadersProvider(),
        SerializersProvider(),
        HttpClientsProvider(),
        ClientsProvider(),
        InteractorsProvider(),
    ]

    context: dict[type, object] = {
        Config: config,
        APIConfig: config.api,
        TracingConfig: config.tracing,
        DatabaseConfig: config.database,
        ClientsConfig: config.clients,
    }

    return make_async_container(*providers, context=context)
