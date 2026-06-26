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
