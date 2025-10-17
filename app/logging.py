"""Application logging configuration using structlog."""

from __future__ import annotations

import logging
import sys
from typing import Any

import structlog


class LogConfig:
    """Central logging configuration."""

    level = logging.INFO
    shared_processors: list[structlog.typing.Processor] = [
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.contextvars.merge_contextvars,
    ]


def configure_logging(level: int | str | None = None) -> None:
    """Configure structlog and standard logging."""
    if isinstance(level, str):
        log_level = logging.getLevelName(level.upper())
        if isinstance(log_level, int):
            resolved_level = log_level
        else:
            resolved_level = LogConfig.level
    elif isinstance(level, int):
        resolved_level = level
    else:
        resolved_level = LogConfig.level

    processor_chain: list[structlog.typing.Processor] = [
        structlog.stdlib.filter_by_level,
        *LogConfig.shared_processors,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]

    structlog.configure(
        processors=[
            *processor_chain,
            structlog.dev.ConsoleRenderer(),
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=resolved_level,
    )


def get_logger(name: str | None = None) -> structlog.stdlib.BoundLogger:
    """Return a structured logger bound to a name."""
    return structlog.get_logger(name)


def bind_request_context(**kwargs: Any) -> structlog.stdlib.BoundLogger:
    """Bind context variables for the current request lifecycle."""
    return structlog.contextvars.bind_contextvars(**kwargs)


def clear_request_context() -> None:
    """Clear context variables after a request completes."""
    structlog.contextvars.clear_contextvars()

