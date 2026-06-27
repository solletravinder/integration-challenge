# integration-challenge

Two implementations for updating account details on a target marketplace:

- **Part 1 — Browser scraper** (`scraper/`): automates the web UI with Playwright.
- **Part 2 — API client** (`api-client/`): calls the published REST API directly with `aiohttp`.

Both generate fake banking and card data, perform the update flow, and log the masked confirmation returned by the server.

---

## Prerequisites

- Python 3.12+
- `uv` (recommended) or `pip`
- Google Chrome (for the scraper’s Playwright browser automation)

---

## Environment variables

Both parts read the same variables from a `.env` file in their respective directories.

| Variable | Required | Description |
|----------|----------|-------------|
| `USERNAME` | Yes | Login email / username |
| `PASSWORD` | Yes | Login password |
| `MFA_CODE` | API client optional, scraper required | MFA code (defaults to `1234` in the API client) |
| `BASE_URL` | No | Target URL (scraper defaults to the marketplace UI, API client defaults to the published REST API base) |

Example `.env`:

```env
USERNAME=you@example.com
PASSWORD=your_password
MFA_CODE=1234
```

---

## Part 1 — Scraper

### Install

```bash
cd scraper
uv sync
uv run playwright install chromium
```

### Run

```bash
uv run python main.py
```

### Approach

- **Page Object Model**: `LoginPage`, `MFAPage`, and `AccountPage` map 1:1 to screens and selectors.
- **Service layer**: `AuthService` and `AccountService` wrap page interactions with retry logic.
- **Fake data**: `generate_test_data()` creates valid Luhn card numbers, random routing/account numbers, and future expiry dates.
- **Error handling**: misconfigured env vars raise `ValidationException` before the browser launches. Unexpected exceptions trigger a screenshot in `reports/screenshots/`.
- **Logging**: `setup_logger()` writes timestamped INFO logs to stdout.

### Tradeoffs

- Slower end-to-end because it drives a real browser.
- Fragile to DOM changes; selectors must be kept in sync with the app.
- Retries via `tenacity` add resilience but can mask transient UI flakiness.

---

## Part 2 — API client

### Install

```bash
cd api-client
uv pip install -e ".[dev]"
```

### Run

```bash
uv run python main.py
```

### Run tests

```bash
# Unit tests only (no network)
uv run pytest -v -m "not integration"

# Integration test only (hits live API, needs valid .env)
uv run pytest -v -m integration

# Full suite
uv run pytest -v
```

### Approach

- **Async HTTP**: `aiohttp` with `ClientTimeout` (default 30s) prevents hung requests.
- **Typed DTOs**: Pydantic models (`BankingUpdateResponse`, `PaymentUpdateResponse`, etc.) validate request/response shapes.
- **Two-step auth**: `POST /auth/token` → `POST /auth/mfa/verify` → bearer token.
- **Error handling**:
  - `AuthException` for 401/403, 429 rate limits, and 5xx server errors.
  - `ValidationException` for 422 validation errors.
  - `MFAException` for invalid MFA codes (distinct from bad credentials).
  - Pydantic `ValidationError` is caught for misconfigured `.env` files.
- **Response parsing**: status is checked before JSON is parsed; `safe_text` / `safe_json` helpers prevent crashes on HTML error pages or unreadable bodies.
- **Logging**: mirrors the scraper’s `setup_logger` formatter with timestamps.

### Tradeoffs

- Faster and more reliable than the scraper because it avoids browser overhead.
- Depends on the API contract; if endpoint paths or response schemas change, the client breaks.
- No built-in retry/backoff for transient failures — failures are reported immediately.

---

## Docker

Both parts can be containerized.

### API client

```bash
cd api-client
docker build -t api-client .
docker run --rm --env-file .env api-client
```

### Scraper

The scraper requires Chrome inside the container. A minimal Docker setup would need a `-base` image with Chrome and Playwright dependencies installed.
