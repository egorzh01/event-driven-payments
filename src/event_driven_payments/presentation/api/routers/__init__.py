from __future__ import annotations

from fastapi import APIRouter

from event_driven_payments.presentation.api.routers import payment

router = APIRouter()
router.include_router(
    router=payment.router,
    tags=["payments"],
)

__all__ = ["router"]
