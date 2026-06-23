from __future__ import annotations

from event_driven_payments.infrastructure.sqlalchemy.models.base import Base


class PaymentOrm(Base):
    __tablename__ = "payments"
