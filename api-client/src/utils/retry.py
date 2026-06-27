import asyncio
import random


def backoff_jitter(attempt: int, base_delay: float, max_delay: float) -> float:
    delay = base_delay * (2 ** (attempt - 1))
    jitter = random.uniform(0, delay)
    return min(delay + jitter, max_delay)


def is_retryable(status: int | None) -> bool:
    if status is None:
        return False
    return status in (429, 500, 502, 503, 504)
