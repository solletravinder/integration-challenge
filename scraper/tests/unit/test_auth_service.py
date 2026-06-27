import pytest
from unittest.mock import AsyncMock
from src.services.auth_service import AuthService


@pytest.fixture
def mock_page():
    return AsyncMock()


@pytest.fixture
def service(mock_page):
    return AuthService(mock_page, "https://marketplace.dev-challenge.com")


@pytest.mark.asyncio
async def test_login_calls_page_actions(service, mock_page):
    mock_page.click.return_value = None
    mock_page.wait_for_load_state.return_value = None

    await service.login("user", "pass")

    assert mock_page.goto.called
    assert mock_page.fill.call_count == 2
    assert mock_page.click.call_count >= 1


@pytest.mark.asyncio
async def test_complete_mfa(service, mock_page):
    mock_page.click.return_value = None
    mock_page.wait_for_load_state.return_value = None

    await service.complete_mfa("123456")

    mock_page.fill.assert_called_with('input[data-input-otp="true"]', "123456")
    assert mock_page.click.call_count >= 1


@pytest.mark.asyncio
async def test_login_waits_for_mfa_selector(service, mock_page):
    mock_page.click.return_value = None
    mock_page.wait_for_load_state.return_value = None

    await service.login("user", "pass")

    mock_page.wait_for_selector.assert_any_call('input[data-input-otp="true"]', timeout=10000)
