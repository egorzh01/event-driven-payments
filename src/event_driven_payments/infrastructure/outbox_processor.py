from __future__ import annotations

import asyncio
import logging
from datetime import UTC, datetime
from typing import TYPE_CHECKING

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
                        await asyncio.sleep(1)
                        continue

                    for event in events:
                        await self._broker.publish(
                            message=event.data,
                            queue=event.event_type,  # Имя очереди динамическое
                            mandatory=True,
                        )
                        event.published_at = datetime.now(UTC)
                    logger.info(f"Successfully published {len(events)} outbox events.")

            except Exception as exc:
                logger.exception("Failed to process outbox events batch", exc_info=exc)
            finally:
                await asyncio.sleep(0.1)
