import asyncio
import logging
import os
from src.config.settings import Settings
from src.utils.logger import setup_logger
from src.services.auth_service import AuthService
from src.services.account_service import AccountService
from src.models.account_update_request import AccountUpdateRequest
from src.utils.fake_data import generate_test_data
from playwright.async_api import async_playwright
from src.exceptions.validation_exception import ValidationException

logger = setup_logger(__name__)


async def run():
    os.makedirs("reports/screenshots", exist_ok=True)
    try:
        settings = Settings()
    except ValidationException as exc:
        logger.error("Invalid configuration: %s", exc)
        raise SystemExit(1) from exc
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=settings.HEADLESS)
        context = await browser.new_context()
        page = await context.new_page()

        try:
            auth = AuthService(page, settings.BASE_URL)
            await auth.login(settings.USERNAME, settings.PASSWORD)
            await auth.complete_mfa(settings.MFA_CODE)
            await page.goto(f"{settings.BASE_URL}/app/account")
            await page.wait_for_load_state("networkidle", timeout=15000)

            bank_details, card_details = generate_test_data()
            request = AccountUpdateRequest(
                bank_details=bank_details,
                card_details=card_details,
            )

            account = AccountService(page)
            result = await account.update_account(request)
            logger.info("Update result: %s", result)
        except Exception:
            ts = __import__("datetime").datetime.now().strftime("%Y%m%d_%H%M%S")
            await page.screenshot(path=f"reports/screenshots/error_{ts}.png")
            logger.exception("Account update failed")
            raise
        finally:
            await browser.close()


def main():
    logging.basicConfig(level=logging.INFO)
    asyncio.run(run())


if __name__ == "__main__":
    main()
