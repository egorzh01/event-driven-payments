from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

    from event_driven_payments.application.events import BaseEvent
    from event_driven_payments.application.interfaces import IEventBus


class OutboxRepository:
    def __init__(self, db_session: AsyncSession) -> None:
        self._db_session = db_session

    async def publish(self, event: BaseEvent) -> None:
        raise NotImplementedError


if TYPE_CHECKING:
    _: IEventBus = OutboxRepository(*[])
