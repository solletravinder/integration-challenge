import sys
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, "src")

from src.services.auth_service import AuthService


@pytest.fixture
def mock_client():
    settings = MagicMock()
    settings.BASE_URL = "https://example.com"
    settings.USERNAME = "user@example.com"
    settings.PASSWORD = "secret"
    settings.MFA_CODE = "1234"
    client = MagicMock()
    client.settings = settings
    client.post = AsyncMock()
    return client, settings


@pytest.fixture
def service(mock_client):
    client, settings = mock_client
    return AuthService(settings, client)


@pytest.mark.asyncio
async def test_request_token_calls_post(service, mock_client):
    client, _ = mock_client
    client.post.return_value = {
        "mfa_required": True,
        "mfa_token": "mfa_abc123",
        "message": "MFA code required",
    }

    result = await service.request_token()

    assert result.mfa_required is True
    assert result.mfa_token == "mfa_abc123"
    client.post.assert_called_once()


@pytest.mark.asyncio
async def test_verify_mfa_calls_post(service, mock_client):
    client, _ = mock_client
    client.post.return_value = {
        "access_token": "eyJ...",
        "token_type": "Bearer",
        "expires_in": 3600,
        "refresh_token": "refresh...",
    }

    result = await service.verify_mfa("mfa_abc123")

    assert result.access_token == "eyJ..."
    assert result.expires_in == 3600
    client.post.assert_called_once()


@pytest.mark.asyncio
async def test_request_token_raises_on_401(service, mock_client):
    client, _ = mock_client
    from src.exceptions.api_error import ApiError

    client.post.side_effect = ApiError("Authentication failed", status=401)

    from src.exceptions.auth_exception import AuthException

    with pytest.raises(AuthException, match="Authentication failed"):
        await service.request_token()


@pytest.mark.asyncio
async def test_verify_mfa_raises_mfa_exception_on_401(service, mock_client):
    client, _ = mock_client
    from src.exceptions.api_error import ApiError

    client.post.side_effect = ApiError("Authentication failed", status=401)

    from src.exceptions.mfa_exception import MFAException

    with pytest.raises(MFAException, match="Invalid MFA code"):
        await service.verify_mfa("mfa_abc123")
