import asyncio
import time
from typing import Any

import aiohttp

from src.config.settings import Settings
from src.exceptions.api_error import ApiError, RateLimitError
from src.utils.http import safe_json, safe_text
from src.utils.retry import backoff_jitter, is_retryable


class ApiClient:
    def __init__(self, settings: Settings, session: aiohttp.ClientSession):
        self.settings = settings
        self.session = session

    async def request(self, method: str, path: str, **kwargs: Any) -> Any:
        url = f"{self.settings.BASE_URL}{path}"
        headers = kwargs.pop("headers", {})
        last_exc: Exception | None = None
        t0 = time.perf_counter()

        for attempt in range(1, self.settings.RETRIES + 2):
            try:
                async with self.session.request(method, url, headers=headers, **kwargs) as resp:
                    latency = (time.perf_counter() - t0) * 1000
                    body = await safe_text(resp)
                    if resp.status == 429:
                        retry_after = _parse_retry_after(resp)
                        err = RateLimitError(
                            "Rate limited",
                            retry_after=retry_after,
                            status=resp.status,
                            body=body,
                            url=url,
                            attempt=attempt,
                        )
                        if attempt <= self.settings.RETRIES + 1:
                            wait = retry_after if retry_after is not None else backoff_jitter(attempt, self.settings.BACKOFF_FACTOR, self.settings.MAX_BACKOFF)
                            raise _Retryable(err, wait)
                        raise err
                    if resp.status in (401, 403):
                        raise ApiError(f"Authentication failed ({resp.status})", status=resp.status, body=body, url=url, attempt=attempt)
                    if resp.status == 422:
                        raise ApiError(f"Validation error", status=resp.status, body=body, url=url, attempt=attempt)
                    if resp.status >= 500 and is_retryable(resp.status):
                        if attempt <= self.settings.RETRIES + 1:
                            wait = backoff_jitter(attempt, self.settings.BACKOFF_FACTOR, self.settings.MAX_BACKOFF)
                            err = ApiError(f"Server error {resp.status}", status=resp.status, body=body, url=url, attempt=attempt)
                            raise _Retryable(err, wait)
                        raise ApiError(f"Server error {resp.status}", status=resp.status, body=body, url=url, attempt=attempt)
                    if resp.status >= 400:
                        raise ApiError(f"Request failed ({resp.status})", status=resp.status, body=body, url=url, attempt=attempt)
                    return await safe_json(resp)
            except _Retryable as exc:
                last_exc = exc.error
                await asyncio.sleep(exc.wait)
            except aiohttp.ClientError as exc:
                last_exc = exc
                if attempt <= self.settings.RETRIES + 1:
                    wait = backoff_jitter(attempt, self.settings.BACKOFF_FACTOR, self.settings.MAX_BACKOFF)
                    await asyncio.sleep(wait)
        if last_exc is not None:
            raise last_exc
        raise ApiError("Request failed", status=500, url=url)

    async def get(self, path: str, **kwargs: Any) -> Any:
        return await self.request("GET", path, **kwargs)

    async def post(self, path: str, **kwargs: Any) -> Any:
        return await self.request("POST", path, **kwargs)

    async def put(self, path: str, **kwargs: Any) -> Any:
        return await self.request("PUT", path, **kwargs)


class _Retryable(Exception):
    def __init__(self, error: ApiError, wait: float):
        self.error = error
        self.wait = wait


def _parse_retry_after(resp: aiohttp.ClientResponse) -> float | None:
    value = resp.headers.get("Retry-After")
    if value is None:
        return None
    try:
        return float(value)
    except ValueError:
        return None
