from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy.dialects.postgresql import insert

from event_driven_payments.infrastructure.sqlalchemy.models.outbox_event import (
    OutboxEventOrm,
)

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

    from event_driven_payments.application.events import BaseEvent
    from event_driven_payments.application.interfaces import IEventBus


class OutboxRepository:
    def __init__(self, db_session: AsyncSession) -> None:
        self._db_session = db_session

    async def publish(self, event: BaseEvent) -> None:
        await self._db_session.execute(
            insert(OutboxEventOrm).values(
                event_type=event.event_type,
                data=event.data.model_dump(mode="json"),
            ),
        )


if TYPE_CHECKING:
    _: IEventBus = OutboxRepository(*[])
