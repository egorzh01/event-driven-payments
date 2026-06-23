from __future__ import annotations

from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import AsyncIterator

    from sqlalchemy.ext.asyncio import AsyncSession


class TransactionManager:
    def __init__(
        self,
        db_session: AsyncSession,
    ) -> None:
        self._db_session = db_session

    @asynccontextmanager
    async def with_transaction(self) -> AsyncIterator[None]:
        try:
            yield
            await self._db_session.commit()
        except Exception:
            await self._db_session.rollback()
            raise


if TYPE_CHECKING:
    from event_driven_payments.application.interfaces import ITransactionManager

    _: ITransactionManager = TransactionManager(*[])
