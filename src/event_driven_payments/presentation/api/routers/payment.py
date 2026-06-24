from __future__ import annotations

from typing import Annotated

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, Header, status

from event_driven_payments.application.usecases.create_payment import (
    CreatePaymentUC,
    CreatePaymentUCRequest,
)
from event_driven_payments.domain.entities import PaymentId
from event_driven_payments.presentation.api.dependencies.auth import auth
from event_driven_payments.presentation.api.presenters.payment import PaymentPresenter
from event_driven_payments.presentation.api.schema.payment import (
    PaymentCreateResponseSchema,
    PaymentListSchema,
    PaymentSchema,
)

router = APIRouter()


@router.get(
    "/payments/{payment_id}",
    response_model=PaymentSchema,
)
@inject
async def get_payment(
    presenter: FromDishka[PaymentPresenter],
    payment_id: PaymentId,
) -> PaymentSchema:
    return await presenter.get_payment(payment_id)


@router.post(
    "/payments",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=PaymentCreateResponseSchema,
    dependencies=[Depends(auth)],
)
@inject
async def create_payment(
    presenter: FromDishka[PaymentPresenter],
    uc: FromDishka[CreatePaymentUC],
    req: CreatePaymentUCRequest,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
) -> PaymentSchema:
    payment_id = await uc(idempotency_key, req)
    return await presenter.get_payment(payment_id)


@router.get(
    "/payments",
    response_model=PaymentListSchema,
)
@inject
async def get_payments(
    presenter: FromDishka[PaymentPresenter],
) -> PaymentListSchema:
    return await presenter.get_payments()
