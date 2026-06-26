from playwright.async_api import Page
from src.models.account_update_request import AccountUpdateRequest
from src.pages.account_page import AccountPage
from src.utils.retry import retry_decorator


class AccountService:
    """Service for updating account details via the AccountPage.

    Wraps Playwright page interactions with retry logic for resilience.
    """

    def __init__(self, page: Page):
        """Initialize the AccountService with a Playwright Page instance.

        Args:
            page: The Playwright Page instance.
        """
        self.page = page
        self.account_page = AccountPage(page)

    @retry_decorator()
    async def update_account(self, request: AccountUpdateRequest) -> dict:
        """Submit bank and card details for the account update flow.

        Navigates to the account page (assumed pre-loaded), fills in
        the provided details, submits the form, and verifies the result.

        Args:
            request: The AccountUpdateRequest containing bank and card details.

        Returns:
            A dictionary of the verified updated fields from the page.
        """
        await self.account_page.update_bank_details(
            request.bank_details.routing_number,
            request.bank_details.account_number,
        )
        await self.account_page.update_card_details(
            request.card_details.card_holder,
            request.card_details.card_number,
            request.card_details.expiry_month,
            request.card_details.expiry_year,
            request.card_details.cvc,
        )
        await self.account_page.save()
        return await self.account_page.verify_update()
