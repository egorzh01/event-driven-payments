from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from pydantic import BaseModel, Field, HttpUrl

from event_driven_payments.application.errors import PaymentAlreadyExistsError
from event_driven_payments.application.events import (
    NewPaymentEvent,
)
from event_driven_payments.domain.entities.payment import Currency, Payment

if TYPE_CHECKING:
    from event_driven_payments.application.interfaces import (
        IEventBus,
        IPaymentRepository,
        ITransactionManager,
    )
    from event_driven_payments.domain.entities import PaymentId


class CreatePaymentUCRequest(BaseModel):
    model_config = {
        "str_strip_whitespace": True,
    }
    amount: Decimal = Field(gt=0)
    currency: Currency
    description: str
    metadata: dict
    webhook_url: HttpUrl


class CreatePaymentUC:
    def __init__(
        self,
        transaction_manager: ITransactionManager,
        payment_repo: IPaymentRepository,
        event_bus: IEventBus,
    ) -> None:
        self._tm = transaction_manager

        self._payment_repo = payment_repo
        self._event_bus = event_bus

    async def __call__(
        self,
        idempotency_key: str,
        req: CreatePaymentUCRequest,
    ) -> PaymentId:
        if await self._payment_repo.get_payment_by_idempotency_key(idempotency_key):
            raise PaymentAlreadyExistsError()
        payment = Payment(
            idempotency_key=idempotency_key,
            amount=req.amount,
            currency=req.currency,
            description=req.description,
            metadata=req.metadata,
            webhook_url=req.webhook_url,
        )
        async with self._tm.with_transaction():
            await self._payment_repo.save_payment(payment)
            await self._event_bus.publish(NewPaymentEvent.new(payment_id=payment.id))

        return payment.id
