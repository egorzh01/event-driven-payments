from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING, Any, Final, override

from dishka import STRICT_VALIDATION, make_async_container
from dishka.integrations.faststream import setup_dishka
from faststream import BaseMiddleware, FastStream, Logger, StreamMessage
from faststream.exceptions import NackMessage
from faststream.rabbit import RabbitBroker
from faststream.security import SASLPlaintext

from event_driven_payments.cmd.configs import ConsumerConfig, PostgresConfig
from event_driven_payments.cmd.dishka_providers import (
    HTTPClientProvider,
    RepositoriesProvider,
    SQLAlchemyProvider,
    UseCasesProvider,
)
from event_driven_payments.infrastructure.consumer import router

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator, Awaitable, Callable

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s %(asctime)s %(name)s: %(message)s",
)


class RetryMiddleware(BaseMiddleware):
    MAX_RETRIES: Final[int] = 3

    @override
    async def consume_scope(
        self,
        call_next: Callable[[StreamMessage[Any]], Awaitable[Any]],
        msg: StreamMessage[Any],
    ) -> Any:
        logger: Logger = self.context.get_local("logger")

        for attempt in range(self.MAX_RETRIES + 1):
            try:
                return await call_next(msg)
            except Exception:
                if attempt == self.MAX_RETRIES:
                    logger.exception("Failed after %s retries.", self.MAX_RETRIES)
                    raise

                logger.exception("Attempt %s failed, retrying...", attempt + 1)
                await asyncio.sleep(2**attempt)
        raise NackMessage(retry=False)


def create_consumer() -> FastStream:
    cfg = ConsumerConfig()
    ioc = make_async_container(
        SQLAlchemyProvider(),
        UseCasesProvider(),
        HTTPClientProvider(),
        RepositoriesProvider(),
        context={
            PostgresConfig: cfg.postgres,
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
        middlewares=[RetryMiddleware],
    )
    broker.include_router(router)

    @asynccontextmanager
    async def lifespan() -> AsyncGenerator[None]:
        yield
        await ioc.close()

    app = FastStream(broker, lifespan=lifespan)

    setup_dishka(ioc, app)
    return app


consumer = create_consumer()
