from playwright.async_api import Page
from src.selectors.selectors import SELECTORS
from src.utils.logger import setup_logger
from src.utils.masking import mask_sensitive

logger = setup_logger(__name__)


class AccountPage:
    """Page Object for the account details page.

    Encapsulates selectors and actions for updating bank and card details
    on the account settings form.
    """

    def __init__(self, page: Page):
        """Initialize the AccountPage with a Playwright Page instance.

        Args:
            page: The Playwright Page instance.
        """
        self.page = page
        self.selectors = SELECTORS["account"]
        self.summary = SELECTORS["summary"]

    async def update_bank_details(self, routing_number: str, account_number: str) -> None:
        logger.info("Updating bank details")
        await self.page.wait_for_selector(self.selectors["bank_routing"], timeout=10000)
        await self.page.fill(self.selectors["bank_routing"], routing_number)
        await self.page.wait_for_selector(self.selectors["account_number"], timeout=10000)
        await self.page.fill(self.selectors["account_number"], account_number)

    async def update_card_details(
        self, card_holder: str, card_number: str, expiry_month: str, expiry_year: str, cvc: str
    ) -> None:
        logger.info("Updating card details")
        await self.page.wait_for_selector(self.selectors["card_holder"], timeout=10000)
        await self.page.fill(self.selectors["card_holder"], card_holder)
        await self.page.wait_for_selector(self.selectors["card_number"], timeout=10000)
        await self.page.fill(self.selectors["card_number"], card_number)
        await self.page.wait_for_selector(self.selectors["expiry_month"], timeout=10000)
        await self.page.fill(self.selectors["expiry_month"], expiry_month)
        await self.page.wait_for_selector(self.selectors["expiry_year"], timeout=10000)
        await self.page.fill(self.selectors["expiry_year"], expiry_year)
        await self.page.wait_for_selector(self.selectors["cvc"], timeout=10000)
        await self.page.fill(self.selectors["cvc"], cvc)

    async def save(self) -> None:
        logger.info("Saving bank details")
        await self.page.click(self.selectors["save_bank"])
        await self.page.wait_for_selector(
            self.summary["bank_routing"], timeout=15000
        )

        logger.info("Saving card details")
        await self.page.click(self.selectors["save_card"])
        await self.page.wait_for_selector(
            self.summary["card_number"], timeout=15000
        )

    async def verify_update(self) -> dict[str, str]:
        """Verify the updated details appear in the page summary section.

        Reloads the page so the server-returned timestamps are visible,
        then collects text content for each summary selector.

        When multiple keys share the same selector (e.g. bank_routing and
        account_number both map to the combined bank display), the element
        is read once and the result is stored under each key.

        Returns:
            A dictionary mapping field names to their displayed values.
        """
        logger.info("Verifying updated details")
        await self.page.reload()
        await self.page.wait_for_load_state("networkidle", timeout=15000)
        updated: dict[str, str] = {}
        selector_map: dict[str, str] = {}
        for key, selector in self.summary.items():
            selector_map.setdefault(selector, []).append(key)
        for selector, keys in selector_map.items():
            try:
                element = await self.page.wait_for_selector(selector, timeout=10000)
                if element:
                    text = await element.text_content()
                    for key in keys:
                        updated[key] = text
            except Exception as exc:
                for key in keys:
                    logger.warning("Could not verify %s: %s", key, exc)
        return updated

    async def get_last_updated_text(self) -> str:
        """Return the masked text of the bank routing summary element.

        Returns:
            The masked summary text, or an empty string if unavailable.
        """
        summary = await self.page.text_content(self.summary.get("bank_routing", ""))
        return mask_sensitive(summary) if summary else ""
