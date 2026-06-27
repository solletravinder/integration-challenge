import pytest
from src.utils.retry import is_retryable


@pytest.mark.parametrize(
    "exc",
    [
        Exception("element not found"),
        Exception("timeout waiting for selector"),
        Exception("TimeoutError: waiting failed"),
    ],
)
def test_is_retryable_true(exc):
    assert is_retryable(exc) is True


@pytest.mark.parametrize(
    "exc",
    [
        ValueError("bad value"),
        TypeError("wrong type"),
        Exception("something else"),
    ],
)
def test_is_retryable_false(exc):
    assert is_retryable(exc) is False


import asyncio
import pytest
from tenacity import stop_after_attempt
from src.utils.retry import retry_decorator


class TestRetryDecorator:
    @pytest.mark.asyncio
    async def test_retry_decorator_success(self):
        call_count = 0

        @retry_decorator()
        async def succeeds():
            nonlocal call_count
            call_count += 1
            return "ok"

        result = await succeeds()
        assert result == "ok"
        assert call_count == 1

    @pytest.mark.asyncio
    async def test_retry_decorator_retries_on_retryable_error(self):
        call_count = 0

        @retry_decorator(stop=stop_after_attempt(3))
        async def fails_then_succeeds():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                from playwright.async_api import TimeoutError as PlaywrightTimeout
                raise PlaywrightTimeout("timeout waiting for selector")
            return "recovered"

        result = await fails_then_succeeds()
        assert result == "recovered"
        assert call_count == 3

    @pytest.mark.asyncio
    async def test_retry_decorator_reraises_non_retryable(self):
        call_count = 0

        @retry_decorator(stop=stop_after_attempt(3))
        async def fails_hard():
            nonlocal call_count
            call_count += 1
            raise ValueError("bad value")

        with pytest.raises(ValueError, match="bad value"):
            await fails_hard()
        assert call_count == 1
