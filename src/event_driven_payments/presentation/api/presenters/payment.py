from __future__ import annotations

from typing import TYPE_CHECKING

from event_driven_payments.application.errors import PaymentNotFoundError
from event_driven_payments.presentation.api.schema.payment import (
    PaymentListSchema,
    PaymentSchema,
)

if TYPE_CHECKING:
    from event_driven_payments.domain.entities import PaymentId
    from event_driven_payments.presentation.api.presenters.interfaces import (
        IPaymentReadRepository,
    )


class PaymentPresenter:
    def __init__(self, payment_repo: IPaymentReadRepository) -> None:
        self._payment_repo = payment_repo

    async def get_payment(self, payment_id: PaymentId) -> PaymentSchema:
        payment = await self._payment_repo.get_payment_by_id(payment_id)
        if not payment:
            raise PaymentNotFoundError
        return PaymentSchema(
            payment_id=payment.id,
            amount=payment.amount,
            currency=payment.currency,
            description=payment.description,
            status=payment.status,
            metadata=payment.metadata,
            idempotency_key=payment.idempotency_key,
            webhook_url=payment.webhook_url,
            created_at=payment.created_at,
            processed_at=payment.processed_at,
        )

    async def get_payments(self) -> PaymentListSchema:
        payments = await self._payment_repo.get_payments()
        return PaymentListSchema(
            payments=[
                PaymentSchema(
                    payment_id=payment.id,
                    amount=payment.amount,
                    currency=payment.currency,
                    description=payment.description,
                    status=payment.status,
                    metadata=payment.metadata,
                    idempotency_key=payment.idempotency_key,
                    webhook_url=payment.webhook_url,
                    created_at=payment.created_at,
                    processed_at=payment.processed_at,
                )
                for payment in payments
            ],
        )
