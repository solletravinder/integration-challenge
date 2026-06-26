from playwright.async_api import Page
from src.exceptions.auth_exception import AuthException
from src.pages.login_page import LoginPage
from src.pages.mfa_page import MFAPage
from src.utils.retry import retry_decorator


class AuthService:
    """Service for performing authentication via the login and MFA pages.

    Wraps Playwright page interactions with retry logic for resilience.
    """

    def __init__(self, page: Page, base_url: str):
        """Initialize the AuthService with a Playwright page and target URL.

        Args:
            page: The Playwright Page instance.
            base_url: The root URL used to construct the login page URL.
        """
        self.page = page
        self.login_page = LoginPage(page, base_url)
        self.mfa_page = MFAPage(page)

    @retry_decorator()
    async def login(self, username: str, password: str) -> None:
        """Log in with the provided credentials.

        Navigates to the login page, enters the username and password,
        and submits the form.

        Args:
            username: The username for authentication.
            password: The password for authentication.
        """
        await self.login_page.load()
        await self.login_page.enter_username(username)
        await self.login_page.enter_password(password)
        await self.login_page.submit()

    @retry_decorator()
    async def complete_mfa(self, code: str) -> None:
        """Complete MFA verification with the provided code.

        Args:
            code: The multi-factor authentication code to submit.
        """
        await self.mfa_page.enter_code(code)
        await self.mfa_page.submit()
