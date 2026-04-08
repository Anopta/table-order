class AppException(Exception):
    status_code: int = 500
    error_code: str = "INTERNAL_ERROR"
    user_message: str = "An unexpected error occurred"

    def __init__(self, message: str | None = None, details: list | None = None):
        self.message = message or self.user_message
        self.details = details
        super().__init__(self.message)


class ValidationError(AppException):
    status_code = 400
    error_code = "VALIDATION_ERROR"
    user_message = "Invalid input data"


class AuthenticationError(AppException):
    status_code = 401
    error_code = "AUTHENTICATION_ERROR"
    user_message = "Invalid credentials"


class AuthorizationError(AppException):
    status_code = 403
    error_code = "AUTHORIZATION_ERROR"
    user_message = "Access denied"


class NotFoundError(AppException):
    status_code = 404
    error_code = "NOT_FOUND"
    user_message = "Resource not found"


class ConflictError(AppException):
    status_code = 409
    error_code = "CONFLICT"
    user_message = "Resource conflict"


class RateLimitError(AppException):
    status_code = 429
    error_code = "RATE_LIMIT_EXCEEDED"
    user_message = "Too many requests"

    def __init__(self, retry_after: int = 60):
        self.retry_after = retry_after
        super().__init__(f"Rate limit exceeded. Retry after {retry_after}s")
