from __future__ import annotations


class ExternalDataError(RuntimeError):
    def __init__(self, upstream: str, message: str, retryable: bool = True) -> None:
        super().__init__(message)
        self.upstream = upstream
        self.retryable = retryable
