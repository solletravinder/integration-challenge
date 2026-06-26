from playwright.async_api import Page
from src.selectors.selectors import SELECTORS
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class LoginPage:
    """Page Object for the login page.

    Encapsulates selectors and actions for navigating to and interacting
    with the login form.
    """

    def __init__(self, page: Page, base_url: str):
        """Initialize the LoginPage with a Playwright page and target URL.

        Args:
            page: The Playwright Page instance.
            base_url: The root URL to navigate to.
        """
        self.page = page
        self.selectors = SELECTORS["login"]
        self.base_url = base_url

    async def load(self) -> None:
        logger.info("Loading login page")
        await self.page.goto(f"{self.base_url}/login")
        await self.page.wait_for_load_state("networkidle", timeout=15000)

    async def enter_username(self, username: str) -> None:
        logger.info("Entering username")
        await self.page.wait_for_selector(self.selectors["username"], timeout=10000)
        await self.page.fill(self.selectors["username"], username)

    async def enter_password(self, password: str) -> None:
        logger.info("Entering password")
        await self.page.wait_for_selector(self.selectors["password"], timeout=10000)
        await self.page.fill(self.selectors["password"], password)

    async def submit(self) -> None:
        logger.info("Submitting login form")
        await self.page.click(self.selectors["submit"])
        await self.page.wait_for_load_state("networkidle", timeout=15000)
        await self.page.wait_for_selector(
            SELECTORS["mfa"]["code"], timeout=10000
        )
