from __future__ import annotations

from unittest.mock import AsyncMock, Mock

import pytest

from event_driven_payments.application.errors import PaymentWebhookError
from event_driven_payments.infrastructure.http_client import HttpClient


@pytest.mark.asyncio
async def test_http_client_get_raises_payment_webhook_error() -> None:
    client = Mock()
    client.get = AsyncMock(side_effect=RuntimeError("network failure"))
    http_client = HttpClient(client=client)

    with pytest.raises(PaymentWebhookError):
        await http_client.get("https://example.com", params={"key": "value"})


@pytest.mark.asyncio
async def test_http_client_get_calls_httpx_client_get() -> None:
    client = Mock()
    client.get = AsyncMock(return_value=Mock())
    http_client = HttpClient(client=client)

    await http_client.get("https://example.com", params={"key": "value"})

    client.get.assert_awaited_once_with("https://example.com", params={"key": "value"})
