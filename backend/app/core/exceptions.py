from fastapi import Request, status
from fastapi.responses import JSONResponse


class AppError(Exception):
    """Base application error mapped to the API's structured error response."""

    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        details: dict | list | str | None = None,
    ):
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details


def not_found(message: str = "Resource not found") -> AppError:
    return AppError("not_found", message, status.HTTP_404_NOT_FOUND)


def forbidden(message: str = "You do not have permission to perform this action") -> AppError:
    return AppError("forbidden", message, status.HTTP_403_FORBIDDEN)


def unauthorized(message: str = "Authentication required") -> AppError:
    return AppError("unauthorized", message, status.HTTP_401_UNAUTHORIZED)


def conflict(message: str = "Conflict", details: dict | list | str | None = None) -> AppError:
    return AppError("conflict", message, status.HTTP_409_CONFLICT, details)


def bad_request(message: str = "Bad request", details: dict | list | str | None = None) -> AppError:
    return AppError("bad_request", message, status.HTTP_400_BAD_REQUEST, details)


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": exc.code, "message": exc.message, "details": exc.details}},
    )
