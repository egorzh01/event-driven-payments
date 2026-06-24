from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import PrimaryKeyConstraint, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from event_driven_payments.domain.entities import PaymentId
from event_driven_payments.domain.entities.payment import (
    Currency,
    Payment,
    PaymentStatus,
)
from event_driven_payments.infrastructure.sqlalchemy.models.base import Base


class PaymentOrm(Base):
    __tablename__ = "payments"
    __table_args__ = (
        PrimaryKeyConstraint("id", name="pk_payments"),
        UniqueConstraint("idempotency_key", name="uq_payments_idempotency_key"),
    )
    id: Mapped[PaymentId] = mapped_column()
    idempotency_key: Mapped[str] = mapped_column()
    amount: Mapped[Decimal] = mapped_column()
    currency: Mapped[Currency] = mapped_column()
    status: Mapped[PaymentStatus] = mapped_column()
    description: Mapped[str] = mapped_column()
    metadata_: Mapped[dict] = mapped_column("metadata")
    webhook_url: Mapped[str] = mapped_column()
    created_at: Mapped[datetime] = mapped_column()
    processed_at: Mapped[datetime | None] = mapped_column()

    def to_domain(self) -> Payment:
        return Payment(
            id=self.id,
            idempotency_key=self.idempotency_key,
            amount=self.amount,
            currency=self.currency,
            description=self.description,
            status=self.status,
            metadata=self.metadata_,
            webhook_url=self.webhook_url,
            created_at=self.created_at,
            processed_at=self.processed_at,
        )
