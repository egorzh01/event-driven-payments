from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

    from event_driven_payments.domain.entities import PaymentId
    from event_driven_payments.domain.entities.payment import Payment


class PaymentRepository:
    def __init__(self, db_session: AsyncSession) -> None:
        self._db_session = db_session

    async def get_payment_by_idempotency_key(
        self,
        idempotency_key: str,
    ) -> Payment | None:
        raise NotImplementedError

    async def save_payment(self, payment: Payment) -> None:
        raise NotImplementedError

    async def get_payment_for_processing(self, payment_id: PaymentId) -> Payment | None:
        raise NotImplementedError


if TYPE_CHECKING:
    from event_driven_payments.application.interfaces import IPaymentRepository

    _: IPaymentRepository = PaymentRepository(*[])
