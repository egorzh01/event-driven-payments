from __future__ import annotations

import asyncio
import contextlib
from random import randint
from typing import TYPE_CHECKING

from event_driven_payments.application.errors import (
    PaymentAlreadyProcessedError,
    PaymentNotFoundError,
    PaymentProcessingError,
    PaymentWebhookError,
)
from event_driven_payments.domain.entities.payment import PaymentStatus

if TYPE_CHECKING:
    from event_driven_payments.application.interfaces import (
        IHttpClient,
        IPaymentRepository,
        ITransactionManager,
    )
    from event_driven_payments.domain.entities import PaymentId
    from event_driven_payments.domain.entities.payment import Payment


class ProcessPaymentUC:
    def __init__(
        self,
        transaction_manager: ITransactionManager,
        payment_repo: IPaymentRepository,
        http_client: IHttpClient,
    ) -> None:
        self._tm = transaction_manager
        self._http_client = http_client
        self._payment_repo = payment_repo

    async def __call__(
        self,
        payment_id: PaymentId,
    ) -> None:
        payment = await self._payment_repo.get_payment_for_processing(payment_id)
        if not payment:
            raise PaymentNotFoundError()
        if payment.status != PaymentStatus.PENDING:
            raise PaymentAlreadyProcessedError()
        async with self._tm.with_transaction():
            try:
                await self._process_payment(payment)
                payment.mark_as_succeeded()
            except PaymentProcessingError:
                payment.mark_as_failed()
            await self._payment_repo.save_payment(payment)

        if payment.webhook_url:
            with contextlib.suppress(PaymentWebhookError):
                await self._http_client.get(
                    url=payment.webhook_url,
                    params={
                        "payment_id": str(payment.id),
                        "status": str(payment.status),
                    },
                )

    async def _process_payment(self, payment: Payment) -> None:
        _ = payment
        await asyncio.sleep(randint(2, 5))
        if not randint(0, 9):
            raise PaymentProcessingError()
