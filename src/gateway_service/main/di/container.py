from dishka import AsyncContainer, Provider, make_async_container
from dishka.integrations.fastapi import FastapiProvider

from gateway_service.main.config.api import APIConfig
from gateway_service.main.config.clients import ClientsConfig
from gateway_service.main.config.config import Config
from gateway_service.main.config.tracing import TracingConfig
from gateway_service.main.di.providers.clients import ClientsProvider
from gateway_service.main.di.providers.config import ConfigProvider
from gateway_service.main.di.providers.http_clients import HttpClientsProvider
from gateway_service.main.di.providers.interactors import InteractorsProvider
from gateway_service.main.di.providers.tracing import TracingProvider


def create_container(config: Config) -> AsyncContainer:
    providers: list[Provider] = [
        FastapiProvider(),
        ConfigProvider(),
        TracingProvider(),
        HttpClientsProvider(),
        ClientsProvider(),
        InteractorsProvider(),
    ]

    context: dict[type, object] = {
        Config: config,
        APIConfig: config.api,
        TracingConfig: config.tracing,
        ClientsConfig: config.clients,
    }

    return make_async_container(*providers, context=context)
