from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import PrimaryKeyConstraint
from sqlalchemy.orm import mapped_column
from uuid_utils import uuid7

from event_driven_payments.infrastructure.sqlalchemy.models.base import Base

if TYPE_CHECKING:
    from datetime import datetime

    from sqlalchemy.orm import Mapped


class OutboxEventOrm(Base):
    __tablename__ = "outbox"
    __table_args__ = (PrimaryKeyConstraint("id", name="pk_outbox"),)
    id: Mapped[UUID] = mapped_column(
        default_factory=lambda: UUID(str(uuid7())),
    )
    event_type: Mapped[str] = mapped_column()
    data: Mapped[dict] = mapped_column()
    published_at: Mapped[datetime | None] = mapped_column()
