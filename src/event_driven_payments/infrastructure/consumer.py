from __future__ import annotations

import logging

from dishka.integrations.faststream import FromDishka, inject
from faststream.rabbit import RabbitExchange, RabbitMessage, RabbitQueue, RabbitRouter

from event_driven_payments.application.errors import (
    PaymentAlreadyProcessedError,
    PaymentProcessingError,
)
from event_driven_payments.application.events import NewPaymentEventData
from event_driven_payments.application.usecases.process_payment import (
    ProcessPaymentUC,
)

router = RabbitRouter()

dlx = RabbitExchange(
    "payments.dlx",
    auto_delete=False,
    durable=True,
)

dlq = RabbitQueue(
    "payments.new.dlq",
    auto_delete=False,
    durable=True,
    routing_key="payments.dlx",
)


@router.subscriber(queue=dlq, exchange=dlx)
async def handle_dlq(msg: RabbitMessage) -> None:
    logging.error("Message moved to DLQ: %s", msg)


main_queue = RabbitQueue(
    "payments.new",
    auto_delete=False,
    durable=True,
    arguments={
        "x-dead-letter-exchange": "payments.dlx",
        "x-dead-letter-routing-key": "payments.dlx",
    },
)


@router.subscriber(main_queue)
@inject
async def process_payments(
    data: NewPaymentEventData,
    uc: FromDishka[ProcessPaymentUC],
) -> None:
    raise PaymentProcessingError
    try:
        await uc(data.payment_id)
        return
    except PaymentAlreadyProcessedError:
        return
