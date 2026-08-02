from __future__ import annotations


class AppError(Exception):
    def __init__(
        self,
        code: str,
        message: str,
        *,
        status_code: int = 400,
        details: dict | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details or {}


class UnauthorizedError(AppError):
    def __init__(self, message: str = "Invalid credentials", **kwargs) -> None:
        super().__init__("unauthorized", message, status_code=401, **kwargs)


class ForbiddenError(AppError):
    def __init__(self, message: str = "Forbidden", **kwargs) -> None:
        super().__init__("forbidden", message, status_code=403, **kwargs)


class NotFoundError(AppError):
    def __init__(self, message: str = "Not found", **kwargs) -> None:
        super().__init__("not_found", message, status_code=404, **kwargs)
