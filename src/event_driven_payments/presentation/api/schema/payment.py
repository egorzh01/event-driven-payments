from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel

from event_driven_payments.domain.entities import PaymentId
from event_driven_payments.domain.entities.payment import Currency, PaymentStatus


class PaymentSchema(BaseModel):
    payment_id: PaymentId
    amount: Decimal
    currency: Currency
    description: str
    status: PaymentStatus
    metadata: dict
    idempotency_key: str
    webhook_url: str | None
    created_at: datetime
    processed_at: datetime | None


class PaymentCreateResponseSchema(BaseModel):
    payment_id: PaymentId
    status: PaymentStatus
    created_at: datetime


class PaymentListSchema(BaseModel):
    payments: list[PaymentSchema]
