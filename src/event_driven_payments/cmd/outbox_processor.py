from __future__ import annotations

import logging
import sys

import uvloop
from dishka import STRICT_VALIDATION, make_async_container
from faststream.rabbit import RabbitBroker
from faststream.security import SASLPlaintext
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from event_driven_payments.cmd.configs import OutboxProcessorConfig, PostgresConfig
from event_driven_payments.cmd.dishka_providers import (
    SQLAlchemyProvider,
)
from event_driven_payments.infrastructure.outbox_processor import OutboxProcessor

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s %(asctime)s %(name)s: %(message)s",
)

logger = logging.getLogger(__name__)


async def main() -> None:
    cfg = OutboxProcessorConfig()
    ioc = make_async_container(
        SQLAlchemyProvider(),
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
    )
    logger.info("Connecting to RabbitMQ: %s:%s", cfg.rabbitmq.host, cfg.rabbitmq.port)
    await broker.connect()
    logger.info("Connected to RabbitMQ: %s:%s", cfg.rabbitmq.host, cfg.rabbitmq.port)
    try:
        processor = OutboxProcessor(
            broker=broker,
            session_factory=await ioc.get(async_sessionmaker[AsyncSession]),
        )
        await processor.run()
    finally:
        await broker.stop()
        await ioc.close()


if __name__ == "__main__":
    try:
        uvloop.run(main())
    except KeyboardInterrupt:
        logger.info("Outbox processor stopped manually.")
        sys.exit(0)
