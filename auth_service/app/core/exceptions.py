class AppError(Exception):
    status_code: int = 500
    detail: str = "Internal server error"

    def __init__(self, detail: str | None = None) -> None:
        if detail is not None:
            self.detail = detail
        super().__init__(self.detail)


class UserAlreadyExistsError(AppError):
    status_code = 409
    detail = "User with this email already exists"


class InvalidCredentialsError(AppError):
    status_code = 401
    detail = "Invalid email or password"


class InvalidTokenError(AppError):
    status_code = 401
    detail = "Invalid token"


class TokenExpiredError(AppError):
    status_code = 401
    detail = "Token has expired"


class UserNotFoundError(AppError):
    status_code = 404
    detail = "User not found"


class PermissionDeniedError(AppError):
    status_code = 403
    detail = "Permission denied"
