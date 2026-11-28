"""Typed exponential-backoff retry helper for external service calls."""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


def retry_sync[T](
    operation: Callable[[], T],
    *,
    attempts: int = 2,
    base_delay: float = 0.05,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> T:
    """Execute operation with bounded exponential backoff on transient failures."""
    last_error: Exception | None = None
    for attempt in range(attempts):
        try:
            return operation()
        except Exception as exc:
            last_error = exc
            if attempt + 1 < attempts:
                sleep_fn(base_delay * (2**attempt))
    raise RuntimeError("Retry exhausted") from last_error
