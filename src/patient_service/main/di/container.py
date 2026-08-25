from dishka import AsyncContainer, Provider, make_async_container
from dishka.integrations.fastapi import FastapiProvider

from patient_service.main.config.api import APIConfig
from patient_service.main.config.config import Config
from patient_service.main.config.database import DatabaseConfig
from patient_service.main.di.providers.config import ConfigProvider
from patient_service.main.di.providers.database import DatabaseProvider
from patient_service.main.di.providers.interactors import InteractorsProvider
from patient_service.main.di.providers.repositories import RepositoriesProvider


def create_container(config: Config) -> AsyncContainer:
    providers: list[Provider] = [
        FastapiProvider(),
        ConfigProvider(),
        DatabaseProvider(),
        InteractorsProvider(),
        RepositoriesProvider(),
    ]

    context: dict[type, object] = {
        Config: config,
        APIConfig: config.api,
        DatabaseConfig: config.database,
    }

    return make_async_container(*providers, context=context)
