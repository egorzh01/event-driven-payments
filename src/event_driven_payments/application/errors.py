from __future__ import annotations


class AppError(Exception):
    http_status_code = 500
    code = "INTERNAL_ERROR"


class PaymentNotFoundError(AppError):
    http_status_code = 404
    code = "PAYMENT_NOT_FOUND"


class PaymentAlreadyExistsError(AppError):
    http_status_code = 409
    code = "PAYMENT_ALREADY_EXISTS"


class PaymentProcessingError(AppError):
    pass


class PaymentAlreadyProcessedError(AppError):
    pass


class PaymentWebhookError(AppError):
    pass
