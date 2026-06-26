import logging
from playwright.async_api import Error as PlaywrightError, TimeoutError as PlaywrightTimeout
from tenacity import (
    AsyncRetrying,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception,
)

logger = logging.getLogger(__name__)


def is_retryable(exc: Exception) -> bool:
    if isinstance(exc, PlaywrightTimeout):
        return True
    if isinstance(exc, PlaywrightError):
        return "timeout" in str(exc).lower() or "element" in str(exc).lower()
    lowered = str(exc).lower()
    return "timeout" in lowered or "element not found" in lowered


def retry_decorator(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10)):
    def decorator(fn):
        async def wrapper(*args, **kwargs):
            async for attempt in AsyncRetrying(
                stop=stop,
                wait=wait,
                retry=retry_if_exception(is_retryable),
                reraise=True,
            ):
                with attempt:
                    return await fn(*args, **kwargs)
        return wrapper
    return decorator
