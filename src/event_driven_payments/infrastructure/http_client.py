from __future__ import annotations

from typing import TYPE_CHECKING

from event_driven_payments.application.errors import PaymentWebhookError

if TYPE_CHECKING:
    import httpx


class HttpClient:
    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client
        pass

    async def get(self, url: str, params: dict[str, str]) -> None:
        try:
            response = await self._client.get(url, params=params)
            response.raise_for_status()
        except Exception as exc:
            raise PaymentWebhookError() from exc
