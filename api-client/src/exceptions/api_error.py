class ApiError(Exception):
    def __init__(self, message: str, status: int, body: str = "", url: str = "", attempt: int = 1):
        super().__init__(message)
        self.status = status
        self.body = body
        self.url = url
        self.attempt = attempt

    def __str__(self) -> str:
        parts = [super().__str__()]
        if self.status is not None:
            parts.append(f"status={self.status}")
        if self.url:
            parts.append(f"url={self.url}")
        if self.attempt > 1:
            parts.append(f"attempt={self.attempt}")
        return f"{', '.join(parts)}"


class RateLimitError(ApiError):
    def __init__(self, message: str = "Rate limited", retry_after: float | None = None, **kwargs):
        kwargs.setdefault("status", 429)
        super().__init__(message, **kwargs)
        self.retry_after = retry_after

    def __str__(self) -> str:
        base = super().__str__()
        if self.retry_after is not None:
            return f"{base}, retry_after={self.retry_after}s"
        return base
