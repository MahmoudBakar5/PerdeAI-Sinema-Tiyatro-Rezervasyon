"""Alan hataları. API katmanı bunları HTTP yanıtına dönüştürür."""


class AppError(Exception):
    status_code = 400

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class AuthenticationError(AppError):
    status_code = 401


class PermissionDeniedError(AppError):
    status_code = 403


class NotFoundError(AppError):
    status_code = 404


class ConflictError(AppError):
    status_code = 409


class PaymentError(AppError):
    status_code = 402


class ValidationError(AppError):
    status_code = 422
