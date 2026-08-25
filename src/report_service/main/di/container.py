from dishka import AsyncContainer, Provider, make_async_container
from dishka.integrations.fastapi import FastapiProvider

from report_service.main.config.api import APIConfig
from report_service.main.config.broker import BrokerConfig
from report_service.main.config.config import Config
from report_service.main.config.database import DatabaseConfig
from report_service.main.config.tracing import TracingConfig
from report_service.main.di.providers.broker import BrokerProvider
from report_service.main.di.providers.config import ConfigProvider
from report_service.main.di.providers.database import DatabaseProvider
from report_service.main.di.providers.interactors import InteractorsProvider
from report_service.main.di.providers.publishers import PublishersProvider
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
        BrokerProvider(),
        PublishersProvider(),
        InteractorsProvider(),
    ]

    context: dict[type, object] = {
        Config: config,
        APIConfig: config.api,
        BrokerConfig: config.broker,
        TracingConfig: config.tracing,
        DatabaseConfig: config.database,
    }

    return make_async_container(*providers, context=context)
