from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from contextlib import AbstractAsyncContextManager

    from pydantic import HttpUrl

    from event_driven_payments.application.events import BaseEvent
    from event_driven_payments.domain.entities import PaymentId
    from event_driven_payments.domain.entities.payment import Payment


class IPaymentRepository(Protocol):
    async def save_payment(self, payment: Payment) -> None: ...
    async def get_payment_by_idempotency_key(
        self,
        idempotency_key: str,
    ) -> Payment | None: ...

    async def get_payment_for_processing(
        self,
        payment_id: PaymentId,
    ) -> Payment | None: ...


class ITransactionManager(Protocol):
    def with_transaction(self) -> AbstractAsyncContextManager[None]: ...


class IEventBus(Protocol):
    async def publish(self, event: BaseEvent) -> None: ...


class HTTPClient(Protocol):
    async def get(self, url: HttpUrl, params: dict[str, str]) -> None: ...
