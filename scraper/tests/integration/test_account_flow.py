import pytest
from playwright.async_api import async_playwright
from src.config.settings import Settings
from src.services.auth_service import AuthService
from src.services.account_service import AccountService
from src.models.account_update_request import AccountUpdateRequest
from src.utils.fake_data import generate_test_data


@pytest.fixture(scope="session")
def settings():
    return Settings()


@pytest.fixture
async def page():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        pg = await context.new_page()
        yield pg
        await browser.close()


@pytest.mark.asyncio
async def test_full_account_flow(page, settings):
    auth_service = AuthService(page, settings.BASE_URL)
    await auth_service.login(settings.USERNAME, settings.PASSWORD)
    await auth_service.complete_mfa(settings.MFA_CODE)

    await page.goto(f"{settings.BASE_URL}/app/account")
    await page.wait_for_load_state("networkidle", timeout=15000)

    bank_details, card_details = generate_test_data()
    request = AccountUpdateRequest(
        bank_details=bank_details,
        card_details=card_details,
    )

    account_service = AccountService(page)
    result = await account_service.update_account(request)

    assert isinstance(result, dict), "Update result must be a dictionary"
    assert result, "Update result dictionary should not be empty"
    expected_keys = ["bank_routing", "account_number", "card_number"]
    found_keys = [k for k in expected_keys if k in result]
    assert len(found_keys) >= 2, f"Expected at least 2 of {expected_keys} in result, got: {list(result.keys())}"
    for key in found_keys:
        assert result[key], f"Value for '{key}' should not be empty"
