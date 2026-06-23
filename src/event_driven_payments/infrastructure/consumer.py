from __future__ import annotations

import asyncio

from aio_pika import logger
from dishka.integrations.faststream import FromDishka, inject
from faststream.rabbit import RabbitExchange, RabbitQueue, RabbitRouter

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
)


@router.subscriber(queue=dlq, exchange=dlx)
async def handle_dlq(data: NewPaymentEventData) -> None:
    logger.error("Message moved to DLQ", extra={"message": data})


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
    for exponent in range(1, 4):
        try:
            await uc(data.payment_id)
            return
        except PaymentAlreadyProcessedError:
            return
        except PaymentProcessingError:
            logger.warning(
                "Payment processing failed",
                extra={
                    "payment_id": data.payment_id,
                    "attempt": exponent,
                    "error": "Payment processing failed",
                },
            )
            await asyncio.sleep(2**exponent)

    raise PaymentProcessingError
