# Integration Challenge Scraper

Automated account update flow for the Marketplace Dev Challenge using Playwright.

## Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) package manager
- Playwright browsers (Chromium)

## Installation

```powershell
uv venv
uv pip install -r requirements.txt
uv run playwright install chromium
```

## Environment Variables

Copy `.env.example` to `.env` and set:

| Variable | Description | Required |
|----------|-------------|----------|
| `USERNAME` | Login username | Yes |
| `PASSWORD` | Login password | Yes |
| `MFA_CODE` | MFA token code | Yes |
| `BASE_URL` | Target URL (default: `https://marketplace.dev-challenge.com`) | No |
| `HEADLESS` | Run browser headless (`true`/`false`) | No |

## Usage

Run the account update flow:

```powershell
uv run python main.py
```

## Tests

```powershell
# Unit tests
uv run pytest tests/unit -v

# Integration tests (requires valid credentials)
uv run pytest tests/integration -v
```

## Approach & Tradeoffs

- **Page Object Model**: Encapsulates selectors and actions per page for maintainability.
- **Pydantic models**: Enforce schema validation on bank/card details before submission.
- **Tenacity retries**: Automatic retry on transient timeouts; increases runtime on persistent failures.
- **Headless default**: Runs without UI for CI; set `HEADLESS=false` for debugging.
- **uv + requirements.txt**: Uses `uv` for fast installs while keeping `requirements.txt` for compatibility; `pyproject.toml` added for pytest/ruff config.
- **Screenshots on failure**: Captured to `reports/screenshots/` for debugging.

## Docker

Build and run the scraper in a container:

```bash
# Build the image
docker build -t scraper .

# Run with environment variables
docker run --env-file .env -v ./reports:/app/reports scraper
```

Or using docker-compose:

```bash
docker-compose up
```

Reports will be persisted to the `reports/` directory on the host.
