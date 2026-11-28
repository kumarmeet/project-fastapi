from typing import Any, Callable
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse


class BooklyException(Exception):
    """Base exception for Bookly application"""
    pass


class InvalidToken(BooklyException):
    """User has provided an invalid or expired token"""
    pass


class RevokedToken(BooklyException):
    """User has provided a token that has been revoked"""
    pass


class AccessTokenRequired(BooklyException):
    """User has provided a refresh token when an access token was required"""
    pass


class RefreshTokenRequired(BooklyException):
    """User has provided an access token when a refresh token was required"""
    pass


class InsufficientPermission(BooklyException):
    """User does not have necessary permissions to perform this action"""
    pass


class BookNotFound(BooklyException):
    """Book with given UID not found"""
    pass


class UserNotFound(BooklyException):
    """User not found with given email and password"""
    pass


class UserAlreadyExists(BooklyException):
    """User already exists with given email and password"""
    pass


def create_exception_handler(
    status_code: int,
    initial_detail: dict[str, Any],
) -> Callable[[Request, Exception], Any]:
    async def exception_handler(request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=status_code,
            content=initial_detail,
        )

    return exception_handler


def register_error_handlers(app: FastAPI):
    """Registers all custom exception handlers on the FastAPI application instance."""

    error_mappings: list[tuple[type[Exception], int, dict[str, Any]]] = [
        (
            InvalidToken,
            status.HTTP_403_FORBIDDEN,
            {
                "message": "Invalid or expired token",
                "error_code": "invalid_token",
            },
        ),
        (
            RevokedToken,
            status.HTTP_403_FORBIDDEN,
            {
                "message": "This token has been revoked",
                "error_code": "revoked_token",
                "resolution": "Please log in again to get a new token",
            },
        ),
        (
            AccessTokenRequired,
            status.HTTP_403_FORBIDDEN,
            {
                "message": "Please provide a valid access token",
                "error_code": "access_token_required",
            },
        ),
        (
            RefreshTokenRequired,
            status.HTTP_403_FORBIDDEN,
            {
                "message": "Please provide a valid refresh token",
                "error_code": "refresh_token_required",
            },
        ),
        (
            InsufficientPermission,
            status.HTTP_403_FORBIDDEN,
            {
                "message": "You do not have enough permissions to perform this action",
                "error_code": "insufficient_permission",
            },
        ),
        (
            BookNotFound,
            status.HTTP_404_NOT_FOUND,
            {
                "message": "Book not found",
                "error_code": "book_not_found",
            },
        ),
        (
            UserNotFound,
            status.HTTP_401_UNAUTHORIZED,
            {
                "message": "Incorrect email or password",
                "error_code": "user_not_found",
            },
        ), (
            UserAlreadyExists,
            status.HTTP_403_FORBIDDEN,
            {
                "message": "User already exists",
                "error_code": "user_alreay_exists",
            },
        ),
    ]

    for exc_class, status_code, initial_detail in error_mappings:
        app.add_exception_handler(
            exc_class,
            create_exception_handler(status_code, initial_detail),
        )

    @app.exception_handler(BooklyException)
    async def bookly_exception_handler(request: Request, exc: BooklyException):
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "message": "An unexpected application error occurred",
                "error_code": "server_error",
            },
        )
