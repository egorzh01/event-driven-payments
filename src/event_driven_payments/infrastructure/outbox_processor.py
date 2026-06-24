from __future__ import annotations

import asyncio
import logging
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from pamqp.commands import Basic
from sqlalchemy import select

from event_driven_payments.infrastructure.sqlalchemy.models.outbox_event import (
    OutboxEventOrm,
)

if TYPE_CHECKING:
    from faststream.rabbit import RabbitBroker
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker


logger = logging.getLogger(__name__)


class OutboxProcessor:
    def __init__(
        self,
        broker: RabbitBroker,
        session_factory: async_sessionmaker[AsyncSession],
        batch_size: int = 100,
    ) -> None:
        self._broker = broker
        self._session_factory = session_factory
        self._batch_size = batch_size

    async def run(self) -> None:
        logger.info("Outbox processor started.")
        while True:
            try:
                async with self._session_factory() as session, session.begin():
                    result = await session.scalars(
                        select(OutboxEventOrm)
                        .with_for_update(skip_locked=True)
                        .where(OutboxEventOrm.published_at.is_(None))
                        .limit(self._batch_size),
                    )
                    events = result.all()

                    if not events:
                        logger.info("No outbox events to process.")
                        await asyncio.sleep(1)
                        continue
                    published_count = 0
                    for event in events:
                        try:
                            result = await self._broker.publish(
                                message=event.data,
                                queue=event.event_type,
                                mandatory=True,
                                timeout=5.0,
                            )
                            if isinstance(result, Basic.Ack):
                                published_count += 1
                                event.published_at = datetime.now(UTC)
                            else:
                                logger.error(
                                    "Message was not acknowledged by RabbitMQ. Result=%r",
                                    result,
                                )
                        except Exception as exc:
                            logger.exception(
                                "Failed to publish outbox event",
                                exc_info=exc,
                            )
                            continue
                    logger.info(
                        f"Successfully published {published_count}/{len(events)} outbox events.",
                    )

            except Exception as exc:
                logger.exception("Failed to process outbox events batch", exc_info=exc)
                await asyncio.sleep(1)
