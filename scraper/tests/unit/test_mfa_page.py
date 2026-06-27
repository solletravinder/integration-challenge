import pytest
from unittest.mock import AsyncMock
from src.pages.mfa_page import MFAPage


@pytest.fixture
def page():
    return AsyncMock()


@pytest.fixture
def mfa_page(page):
    return MFAPage(page)


@pytest.mark.asyncio
async def test_enter_code(mfa_page, page):
    await mfa_page.enter_code("123456")
    page.wait_for_selector.assert_called_with('input[data-input-otp="true"]', timeout=10000)
    page.fill.assert_called_with('input[data-input-otp="true"]', "123456")


@pytest.mark.asyncio
async def test_submit(mfa_page, page):
    page.click.return_value = None
    page.wait_for_load_state.return_value = None

    await mfa_page.submit()

    page.click.assert_called_with('button[type="submit"]')
    page.wait_for_load_state.assert_called_with("networkidle", timeout=10000)
