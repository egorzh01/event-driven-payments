from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum
from typing import Self
from uuid import UUID

from pydantic import BaseModel, Field, HttpUrl, model_validator
from uuid_utils import uuid7

from event_driven_payments.domain.entities import BASE_ENTITY_CONFIG, PaymentId


class Currency(StrEnum):
    RUB = "RUB"
    USD = "USD"
    EUR = "EUR"


class PaymentStatus(StrEnum):
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


# Я не поклонник бойлерплейта, поэтому чистый dataclass для доменных сущностей я не использую
# Но могу если нужно # noqa: RUF003
class Payment(BaseModel):
    model_config = {
        **BASE_ENTITY_CONFIG,
    }
    id: PaymentId = Field(
        frozen=True,
        default_factory=lambda: PaymentId(UUID(str(uuid7()))),
    )
    amount: Decimal = Field(gt=0, frozen=True)
    currency: Currency = Field(frozen=True)
    description: str
    status: PaymentStatus = Field(
        default=PaymentStatus.PENDING,
    )
    metadata: dict
    idempotency_key: str = Field(
        frozen=True,
    )
    webhook_url: HttpUrl | None
    created_at: datetime = Field(
        frozen=True,
        default_factory=lambda: datetime.now(UTC),
    )
    processed_at: datetime | None = Field(
        default=None,
    )

    @model_validator(mode="after")
    def validate_dts(self) -> Self:
        if self.processed_at and self.processed_at < self.created_at:
            raise ValueError("processed_at must be greater than created_at")
        return self

    def mark_as_succeeded(self) -> Self:
        self.status = PaymentStatus.SUCCEEDED
        self.processed_at = datetime.now(UTC)
        return self

    def mark_as_failed(self) -> Self:
        self.status = PaymentStatus.FAILED
        self.processed_at = datetime.now(UTC)
        return self
