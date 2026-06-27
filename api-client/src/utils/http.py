import aiohttp
from typing import Any


async def safe_text(resp: aiohttp.ClientResponse) -> str:
    try:
        return await resp.text()
    except Exception:
        return f"<unreadable body, status={resp.status}>"


async def safe_json(resp: aiohttp.ClientResponse) -> Any:
    ctype = resp.headers.get("Content-Type", "")
    if "application/json" not in ctype:
        raise ValueError(f"Expected JSON response, got {ctype}")
    try:
        return await resp.json()
    except Exception as exc:
        raise ValueError(f"Invalid JSON response: {exc}") from exc
