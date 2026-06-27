import sys
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, "src")

from src.services.account_service import AccountService


@pytest.fixture
def mock_client():
    settings = MagicMock()
    settings.BASE_URL = "https://example.com"
    client = MagicMock()
    client.settings = settings
    client.put = AsyncMock()
    return client, settings


@pytest.fixture
def service(mock_client):
    client, settings = mock_client
    return AccountService(settings, client, "token")


@pytest.mark.asyncio
async def test_update_banking_calls_put(service, mock_client):
    client, _ = mock_client
    client.put.return_value = {
        "routing_masked": "•••••0021",
        "account_masked": "••••••7890",
        "token": "btok_123",
    }

    result = await service.update_banking("021000021", "1234567890")

    from src.models.banking import BankingUpdateResponse

    assert isinstance(result, BankingUpdateResponse)
    assert result.routing_masked == "•••••0021"
    assert result.account_masked == "••••••7890"
    client.put.assert_called_once()


@pytest.mark.asyncio
async def test_update_payment_calls_put(service, mock_client):
    client, _ = mock_client
    client.put.return_value = {
        "card_brand": "visa",
        "last4": "4242",
        "exp_month": 12,
        "exp_year": 2027,
        "token": "tok_456",
    }

    result = await service.update_payment(
        cardholder_name="Test User",
        card_number="4242424242424242",
        exp_month=12,
        exp_year=2027,
        cvc="123",
    )

    from src.models.payment import PaymentUpdateResponse

    assert isinstance(result, PaymentUpdateResponse)
    assert result.card_brand == "visa"
    assert result.last4 == "4242"
    assert result.exp_month == 12
    assert result.exp_year == 2027
    assert result.token == "tok_456"


@pytest.mark.asyncio
async def test_update_banking_raises_on_401(service, mock_client):
    client, _ = mock_client
    from src.exceptions.api_error import ApiError

    client.put.side_effect = ApiError("Authentication failed", status=401)

    from src.exceptions.auth_exception import AuthException

    with pytest.raises(AuthException, match="Unauthorized"):
        await service.update_banking("021000021", "1234567890")


@pytest.mark.asyncio
async def test_update_banking_raises_on_422(service, mock_client):
    client, _ = mock_client
    from src.exceptions.api_error import ApiError

    client.put.side_effect = ApiError("Validation error", status=422)

    from src.exceptions.validation_exception import ValidationException

    with pytest.raises(ValidationException, match="Validation error"):
        await service.update_banking("021000021", "1234567890")


@pytest.mark.asyncio
async def test_update_banking_raises_on_429(service, mock_client):
    client, _ = mock_client
    from src.exceptions.api_error import RateLimitError

    client.put.side_effect = RateLimitError("Rate limited")

    from src.exceptions.auth_exception import AuthException

    with pytest.raises(AuthException, match="Rate limited"):
        await service.update_banking("021000021", "1234567890")


@pytest.mark.asyncio
async def test_update_banking_raises_on_500(service, mock_client):
    client, _ = mock_client
    from src.exceptions.api_error import ApiError

    client.put.side_effect = ApiError("Server error 500", status=500)

    from src.exceptions.auth_exception import AuthException

    with pytest.raises(AuthException, match="Server error 500"):
        await service.update_banking("021000021", "1234567890")
