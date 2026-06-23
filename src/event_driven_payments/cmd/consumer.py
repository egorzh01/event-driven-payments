from __future__ import annotations

from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

from dishka import STRICT_VALIDATION, make_async_container
from dishka.integrations.faststream import setup_dishka
from faststream import FastStream
from faststream.nats import ConsumerConfig
from faststream.rabbit import RabbitBroker
from faststream.security import SASLPlaintext

from event_driven_payments.cmd.configs import PostgresConfig
from event_driven_payments.cmd.dishka_providers import (
    RepositoriesProvider,
    SQLAlchemyProvider,
    UseCasesProvider,
)

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator


def create_consumer() -> FastStream:
    cfg = ConsumerConfig()
    ioc = make_async_container(
        SQLAlchemyProvider(),
        UseCasesProvider(),
        RepositoriesProvider(),
        context={
            PostgresConfig: cfg,
        },
        validation_settings=STRICT_VALIDATION,
    )
    broker = RabbitBroker(
        host=cfg.rabbitmq.host,
        port=cfg.rabbitmq.port,
        security=SASLPlaintext(
            username=cfg.rabbitmq.username,
            password=cfg.rabbitmq.password,
        ),
    )

    @asynccontextmanager
    async def lifespan() -> AsyncGenerator[None]:
        yield
        await ioc.close()

    app = FastStream(broker, lifespan=lifespan)
    setup_dishka(ioc, app)
    return app


consumer = create_consumer()
