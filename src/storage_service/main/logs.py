from typing import Any, Final

import structlog
from structlog.typing import Processor

from storage_service.main.config.logging import LoggingConfig


_STREAM_HANDLER: Final[str] = "default"


def configure_logging(config: LoggingConfig) -> dict[str, Any]:
    processors: list[Processor] = _processors(config)

    structlog.configure(
        processors=[*processors, structlog.stdlib.ProcessorFormatter.wrap_for_formatter],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    logger_config: dict[str, Any] = {
        "level": config.level,
        "handlers": [_STREAM_HANDLER],
        "propagate": False,
    }

    return {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            _STREAM_HANDLER: {
                "()": structlog.stdlib.ProcessorFormatter,
                "processor": _renderer(config),
                "foreign_pre_chain": processors,
            },
        },
        "handlers": {
            _STREAM_HANDLER: {
                "class": "logging.StreamHandler",
                "formatter": _STREAM_HANDLER,
                "stream": "ext://sys.stdout",
            },
        },
        "root": {"level": config.level, "handlers": [_STREAM_HANDLER]},
        "loggers": {
            "uvicorn": logger_config,
            "uvicorn.error": logger_config,
            "uvicorn.access": logger_config,
        },
    }


def _processors(config: LoggingConfig) -> list[Processor]:
    processors: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.UnicodeDecoder(),
    ]

    if config.json_format:
        # ConsoleRenderer formats exceptions on its own and chokes on dict tracebacks.
        processors.append(structlog.processors.dict_tracebacks)

    return processors


def _renderer(config: LoggingConfig) -> Processor:
    if config.json_format:
        return structlog.processors.JSONRenderer(sort_keys=True, ensure_ascii=False)
    return structlog.dev.ConsoleRenderer(colors=True)
