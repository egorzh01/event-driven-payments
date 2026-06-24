from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import PrimaryKeyConstraint, text
from sqlalchemy.orm import Mapped, mapped_column

from event_driven_payments.infrastructure.sqlalchemy.models.base import Base


class OutboxEventOrm(Base):
    __tablename__ = "outbox"
    __table_args__ = (PrimaryKeyConstraint("id", name="pk_outbox"),)
    id: Mapped[UUID] = mapped_column(server_default=text("uuidv7()"))
    event_type: Mapped[str] = mapped_column()
    data: Mapped[dict] = mapped_column()
    published_at: Mapped[datetime | None] = mapped_column()
