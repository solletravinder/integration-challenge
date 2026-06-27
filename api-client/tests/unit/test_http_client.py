import asyncio
from unittest.mock import MagicMock

import pytest

from src.config.settings import Settings
from src.exceptions.api_error import ApiError, RateLimitError
from src.utils.http_client import ApiClient, _parse_retry_after
from src.utils.retry import backoff_jitter, is_retryable


class MockResponse:
    def __init__(self, json_data, status, headers=None, text_data=None, content_type="application/json"):
        self._json_data = json_data
        self._text_data = text_data
        self.status = status
        self.headers = headers or {}
        if "Content-Type" not in self.headers:
            self.headers["Content-Type"] = content_type

    async def json(self):
        return self._json_data

    async def text(self):
        return self._text_data or str(self._json_data)

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        pass


@pytest.fixture
def settings():
    s = MagicMock(spec=Settings)
    s.BASE_URL = "https://example.com"
    s.RETRIES = 3
    s.BACKOFF_FACTOR = 1.0
    s.MAX_BACKOFF = 60.0
    return s


@pytest.fixture
def client(settings):
    session = MagicMock()
    return ApiClient(settings, session)


@pytest.mark.asyncio
async def test_request_success(client):
    client.session.request.return_value = MockResponse({"ok": True}, 200)

    result = await client.request("GET", "/test")

    assert result == {"ok": True}
    client.session.request.assert_called_once()


@pytest.mark.asyncio
async def test_request_retries_on_500(client):
    client.session.request.side_effect = [
        MockResponse({"error": "fail"}, 500),
        MockResponse({"ok": True}, 200),
    ]

    result = await client.request("GET", "/test")

    assert result == {"ok": True}
    assert client.session.request.call_count == 2


@pytest.mark.asyncio
async def test_request_retries_on_429(client):
    client.session.request.side_effect = [
        MockResponse({"error": "rate"}, 429, headers={"Retry-After": "0.1"}),
        MockResponse({"ok": True}, 200),
    ]

    result = await client.request("GET", "/test")

    assert result == {"ok": True}
    assert client.session.request.call_count == 2


@pytest.mark.asyncio
async def test_request_raises_rate_limit_after_exhausted(client):
    client.session.request.return_value = MockResponse({"error": "rate"}, 429, headers={"Retry-After": "0.1"})

    from src.exceptions.api_error import RateLimitError

    with pytest.raises(RateLimitError):
        await client.request("GET", "/test")


@pytest.mark.asyncio
async def test_request_raises_on_401(client):
    client.session.request.return_value = MockResponse("Unauthorized", 401)

    from src.exceptions.api_error import ApiError

    with pytest.raises(ApiError, match="Authentication failed"):
        await client.request("GET", "/test")


@pytest.mark.asyncio
async def test_request_raises_on_422(client):
    client.session.request.return_value = MockResponse('{"detail":"err"}', 422)

    from src.exceptions.api_error import ApiError

    with pytest.raises(ApiError, match="Validation error"):
        await client.request("GET", "/test")


@pytest.mark.asyncio
async def test_request_raises_on_404(client):
    client.session.request.return_value = MockResponse("Not found", 404)

    from src.exceptions.api_error import ApiError

    with pytest.raises(ApiError, match="Request failed"):
        await client.request("GET", "/test")


@pytest.mark.asyncio
async def test_request_retries_on_client_error(client):
    import aiohttp

    client.session.request.side_effect = [
        aiohttp.ClientError("network"),
        MockResponse({"ok": True}, 200),
    ]

    result = await client.request("GET", "/test")

    assert result == {"ok": True}
    assert client.session.request.call_count == 2


def test_parse_retry_after_with_header():
    resp = MagicMock()
    resp.headers = {"Retry-After": "2.5"}
    assert _parse_retry_after(resp) == 2.5


def test_parse_retry_after_without_header():
    resp = MagicMock()
    resp.headers = {}
    assert _parse_retry_after(resp) is None


def test_parse_retry_after_invalid():
    resp = MagicMock()
    resp.headers = {"Retry-After": "invalid"}
    assert _parse_retry_after(resp) is None


def test_backoff_jitter():
    delay = backoff_jitter(1, 1.0, 60.0)
    assert 1.0 <= delay <= 2.0


def test_backoff_jitter_capped():
    delay = backoff_jitter(10, 1.0, 5.0)
    assert delay <= 5.0


@pytest.mark.parametrize("status,expected", [
    (429, True),
    (500, True),
    (502, True),
    (503, True),
    (504, True),
    (400, False),
    (404, False),
    (200, False),
    (None, False),
])
def test_is_retryable(status, expected):
    assert is_retryable(status) is expected
