class CacheUnavailableError(Exception):
    """Raised when Redis cache operations cannot be completed."""

    def __init__(
        self,
        message: str = "Redis cache is unavailable",
    ) -> None:
        super().__init__(message)
