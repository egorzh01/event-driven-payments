from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from event_driven_payments.domain.entities import PaymentId
    from event_driven_payments.domain.entities.payment import Payment


class IPaymentReadRepository(Protocol):
    async def get_payment_by_id(self, payment_id: PaymentId) -> Payment | None: ...
    async def get_payments(self) -> list[Payment]: ...
