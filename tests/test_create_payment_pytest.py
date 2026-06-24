from __future__ import annotations

from contextlib import asynccontextmanager
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import AsyncMock, Mock

import pytest

from event_driven_payments.application.errors import PaymentAlreadyExistsError
from event_driven_payments.application.usecases.create_payment import (
    CreatePaymentUC,
    CreatePaymentUCRequest,
)
from event_driven_payments.domain.entities.payment import Currency

if TYPE_CHECKING:
    from collections.abc import AsyncIterator


@asynccontextmanager
async def dummy_transaction() -> AsyncIterator[None]:
    yield


@pytest.mark.asyncio
async def test_create_payment_publishes_event_and_returns_payment_id() -> None:
    transaction_manager = Mock()
    transaction_manager.with_transaction.return_value = dummy_transaction()

    payment_repo = AsyncMock()
    payment_repo.get_payment_by_idempotency_key.return_value = None
    payment_repo.save_payment.return_value = None

    event_bus = AsyncMock()
    event_bus.publish.return_value = None

    uc = CreatePaymentUC(
        transaction_manager=transaction_manager,
        payment_repo=payment_repo,
        event_bus=event_bus,
    )

    request = CreatePaymentUCRequest(
        amount=Decimal("10.00"),
        currency=Currency.USD,
        description="Test payment",
        metadata={"order_id": "123"},
        webhook_url="https://example.com/webhook",
    )

    payment_id = await uc("idempotency-key", request)

    assert payment_id is not None
    payment_repo.get_payment_by_idempotency_key.assert_awaited_once_with(
        "idempotency-key",
    )
    payment_repo.save_payment.assert_awaited_once()
    event_bus.publish.assert_awaited_once()
    published_event = event_bus.publish.call_args.args[0]
    assert published_event.event_type == "payments.new"


@pytest.mark.asyncio
async def test_create_payment_raises_if_payment_exists() -> None:
    transaction_manager = Mock()
    transaction_manager.with_transaction.return_value = dummy_transaction()

    payment_repo = AsyncMock()
    payment_repo.get_payment_by_idempotency_key.return_value = object()

    event_bus = AsyncMock()

    uc = CreatePaymentUC(
        transaction_manager=transaction_manager,
        payment_repo=payment_repo,
        event_bus=event_bus,
    )

    request = CreatePaymentUCRequest(
        amount=Decimal("10.00"),
        currency=Currency.EUR,
        description="Test payment",
        metadata={"order_id": "123"},
        webhook_url="https://example.com/webhook",
    )

    with pytest.raises(PaymentAlreadyExistsError):
        await uc("idempotency-key", request)

    payment_repo.save_payment.assert_not_awaited()
    event_bus.publish.assert_not_awaited()
