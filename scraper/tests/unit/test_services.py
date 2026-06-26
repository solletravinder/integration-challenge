import pytest
from unittest.mock import AsyncMock
from src.models.account_update_request import AccountUpdateRequest
from src.models.bank_details import BankDetails
from src.models.card_details import CardDetails
from src.services.account_service import AccountService


@pytest.fixture
def mock_page():
    return AsyncMock()


@pytest.fixture
def service(mock_page):
    return AccountService(mock_page)


@pytest.fixture
def valid_request():
    return AccountUpdateRequest(
        bank_details=BankDetails(
            routing_number="110000000",
            account_number="0001234567890",
        ),
        card_details=CardDetails(
            card_holder="Integration Test",
            card_number="4111111111111111",
            expiry_month="12",
            expiry_year="30",
            cvc="123",
        ),
    )


@pytest.mark.asyncio
async def test_update_account(service, mock_page, valid_request):
    mock_page.wait_for_selector = AsyncMock()
    mock_page.text_content = AsyncMock(return_value="updated")

    result = await service.update_account(valid_request)

    assert isinstance(result, dict)
    assert mock_page.click.call_count >= 1
