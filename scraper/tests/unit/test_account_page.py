import pytest
from unittest.mock import AsyncMock, MagicMock
from src.pages.account_page import AccountPage


@pytest.fixture
def page():
    return AsyncMock()


@pytest.fixture
def account_page(page):
    return AccountPage(page)


@pytest.mark.asyncio
async def test_update_bank_details(account_page, page):
    await account_page.update_bank_details("110000000", "0001234567890")
    page.fill.assert_any_call("#bank-routing", "110000000")
    page.fill.assert_any_call("#bank-account", "0001234567890")


@pytest.mark.asyncio
async def test_update_card_details(account_page, page):
    await account_page.update_card_details("Test User", "4111111111111111", "12", "30", "123")
    page.fill.assert_any_call("#card-holder", "Test User")
    page.fill.assert_any_call("#card-number", "4111111111111111")
    page.fill.assert_any_call("#card-exp-month", "12")
    page.fill.assert_any_call("#card-exp-year", "30")
    page.fill.assert_any_call("#card-cvc", "123")


@pytest.mark.asyncio
async def test_save(account_page, page):
    page.click.return_value = None
    page.wait_for_load_state.return_value = None

    await account_page.save()

    assert page.click.call_count == 2
    page.click.assert_any_call('button:has-text("Save Banking Details")')
    page.click.assert_any_call('button:has-text("Save Payment Method")')


@pytest.mark.asyncio
async def test_verify_update_success(account_page, page):
    mock_el = AsyncMock()
    mock_el.text_content.return_value = "•••• •••• •••• 1111"
    page.wait_for_selector.return_value = mock_el

    result = await account_page.verify_update()

    assert "card_number" in result or len(result) >= 1


@pytest.mark.asyncio
async def test_verify_update_missing_selectors(account_page, page, caplog):
    page.wait_for_selector.side_effect = Exception("element not found")

    result = await account_page.verify_update()

    assert isinstance(result, dict)
    assert result == {}


@pytest.mark.asyncio
async def test_get_last_updated_text(account_page, page):
    page.text_content.return_value = "1234567890123456"
    text = await account_page.get_last_updated_text()
    assert text == "••••••••••••3456"

    page.text_content.return_value = None
    text = await account_page.get_last_updated_text()
    assert text == ""
