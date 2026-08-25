from dishka import AsyncContainer, Provider, make_async_container
from dishka.integrations.fastapi import FastapiProvider

from report_service.main.config.api import APIConfig
from report_service.main.config.config import Config
from report_service.main.config.database import DatabaseConfig
from report_service.main.di.providers.config import ConfigProvider
from report_service.main.di.providers.database import DatabaseProvider
from report_service.main.di.providers.interactors import InteractorsProvider
from report_service.main.di.providers.readers import ReadersProvider


def create_container(config: Config) -> AsyncContainer:
    providers: list[Provider] = [
        FastapiProvider(),
        ConfigProvider(),
        DatabaseProvider(),
        ReadersProvider(),
        InteractorsProvider(),
    ]

    context: dict[type, object] = {
        Config: config,
        APIConfig: config.api,
        DatabaseConfig: config.database,
    }

    return make_async_container(*providers, context=context)
