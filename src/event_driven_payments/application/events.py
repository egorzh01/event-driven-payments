from __future__ import annotations

from typing import Literal, NewType
from uuid import UUID

from pydantic import BaseModel

from event_driven_payments.domain.entities import PaymentId

EventId = NewType("EventId", UUID)


class BaseEvent(BaseModel):
    model_config = {"frozen": True}
    event_type: str
    data: BaseModel


class BaseEventData(BaseModel):
    model_config = {"frozen": True}


class NewPaymentEventData(BaseEventData):
    payment_id: PaymentId


class NewPaymentEvent(BaseEvent):
    event_type: Literal["payments.new"] = "payments.new"
    data: NewPaymentEventData

    @classmethod
    def new(cls, payment_id: PaymentId) -> NewPaymentEvent:
        return cls(data=NewPaymentEventData(payment_id=payment_id))
