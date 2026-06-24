from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError

from event_driven_payments.application.errors import PaymentAlreadyExistsError
from event_driven_payments.infrastructure.sqlalchemy.models.payment import PaymentOrm

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

    from event_driven_payments.domain.entities import PaymentId
    from event_driven_payments.domain.entities.payment import Payment
    from event_driven_payments.presentation.api.presenters.interfaces import (
        IPaymentReadRepository,
    )


class PaymentRepository:
    def __init__(self, db_session: AsyncSession) -> None:
        self._db_session = db_session

    async def get_payment_by_idempotency_key(
        self,
        idempotency_key: str,
    ) -> Payment | None:
        payment = await self._db_session.scalar(
            select(PaymentOrm).where(PaymentOrm.idempotency_key == idempotency_key),
        )
        return payment.to_domain() if payment else None

    async def save_payment(self, payment: Payment) -> None:
        try:
            await self._db_session.execute(
                insert(PaymentOrm)
                .values(
                    id=payment.id,
                    idempotency_key=payment.idempotency_key,
                    amount=payment.amount,
                    currency=payment.currency,
                    status=payment.status,
                    description=payment.description,
                    metadata_=payment.metadata,
                    webhook_url=payment.webhook_url,
                    created_at=payment.created_at,
                    processed_at=payment.processed_at,
                )
                .on_conflict_do_update(
                    index_elements=[PaymentOrm.id],
                    set_={
                        PaymentOrm.idempotency_key: payment.idempotency_key,
                        PaymentOrm.amount: payment.amount,
                        PaymentOrm.currency: payment.currency,
                        PaymentOrm.status: payment.status,
                        PaymentOrm.description: payment.description,
                        PaymentOrm.metadata_: payment.metadata,
                        PaymentOrm.webhook_url: payment.webhook_url,
                        PaymentOrm.created_at: payment.created_at,
                        PaymentOrm.processed_at: payment.processed_at,
                    },
                ),
            )
        except IntegrityError as exc:
            constraint_name = getattr(exc.orig, "constraint_name", None)
            if constraint_name == "uq_payments_idempotency_key":
                raise PaymentAlreadyExistsError() from exc

    async def get_payment_for_processing(
        self,
        payment_id: PaymentId,
    ) -> Payment | None:
        payment = await self._db_session.scalar(
            select(PaymentOrm)
            .with_for_update(skip_locked=True)
            .where(PaymentOrm.id == payment_id),
        )
        return payment.to_domain() if payment else None

    async def get_payment_by_id(self, payment_id: PaymentId) -> Payment | None:
        payment = await self._db_session.scalar(
            select(PaymentOrm).where(PaymentOrm.id == payment_id),
        )
        return payment.to_domain() if payment else None

    async def get_payments(self) -> list[Payment]:
        payments = await self._db_session.scalars(select(PaymentOrm))
        return [payment.to_domain() for payment in payments]


if TYPE_CHECKING:
    from event_driven_payments.application.interfaces import IPaymentRepository

    _: IPaymentRepository = PaymentRepository(*[])
    _: IPaymentReadRepository = PaymentRepository(*[])
