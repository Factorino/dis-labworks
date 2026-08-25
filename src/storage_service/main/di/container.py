from dishka import AsyncContainer, Provider, make_async_container
from dishka.integrations.fastapi import FastapiProvider

from storage_service.main.config.api import APIConfig
from storage_service.main.config.broker import BrokerConfig
from storage_service.main.config.config import Config
from storage_service.main.config.storage import StorageConfig
from storage_service.main.config.tracing import TracingConfig
from storage_service.main.di.providers.broker import BrokerProvider
from storage_service.main.di.providers.config import ConfigProvider
from storage_service.main.di.providers.interactors import InteractorsProvider
from storage_service.main.di.providers.storage import StorageProvider
from storage_service.main.di.providers.tracing import TracingProvider


def create_container(config: Config) -> AsyncContainer:
    providers: list[Provider] = [
        FastapiProvider(),
        ConfigProvider(),
        BrokerProvider(),
        TracingProvider(),
        StorageProvider(),
        InteractorsProvider(),
    ]

    context: dict[type, object] = {
        Config: config,
        APIConfig: config.api,
        BrokerConfig: config.broker,
        TracingConfig: config.tracing,
        StorageConfig: config.storage,
    }

    return make_async_container(*providers, context=context)
