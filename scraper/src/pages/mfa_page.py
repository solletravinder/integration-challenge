from playwright.async_api import Page
from src.selectors.selectors import SELECTORS
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class MFAPage:
    """Page Object for the multi-factor authentication page.

    Encapsulates selectors and actions for interacting with the MFA form
    after successful primary authentication.
    """

    def __init__(self, page: Page):
        """Initialize the MFAPage with a Playwright Page instance.

        Args:
            page: The Playwright Page instance.
        """
        self.page = page
        self.selectors = SELECTORS["mfa"]

    async def enter_code(self, code: str) -> None:
        logger.info("Entering MFA code")
        await self.page.wait_for_selector(self.selectors["code"], timeout=10000)
        await self.page.fill(self.selectors["code"], code)

    async def submit(self) -> None:
        """Submit the MFA form and wait for the next page to load."""
        logger.info("Submitting MFA form")
        await self.page.click(self.selectors["submit"])
        await self.page.wait_for_load_state("networkidle", timeout=10000)
