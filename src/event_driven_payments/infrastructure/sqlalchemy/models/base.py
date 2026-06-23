from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import EmailStr
from sqlalchemy import Integer, String
from sqlalchemy.dialects.postgresql import JSONB, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase

from event_driven_payments.domain.entities import PaymentId
from event_driven_payments.domain.entities.payment import Currency, PaymentStatus

TYPE_ANNOTATION_MAP = {
    EmailStr: String(),
    int: Integer(),
    datetime: TIMESTAMP(timezone=True),
    UUID: PGUUID(as_uuid=True),
    PaymentId: PGUUID(as_uuid=True),
    Currency: String(),
    PaymentStatus: String(),
    dict: JSONB(),
}


class Base(AsyncAttrs, DeclarativeBase):
    type_annotation_map = TYPE_ANNOTATION_MAP
