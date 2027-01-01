class ApplicationError(Exception):
    """Expected business-rule failure. Mapped to HTTP 400 by a single exception handler."""

    def __init__(self, code: str, message: str, details: dict[str, object] | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details or {}
