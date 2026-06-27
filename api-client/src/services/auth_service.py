import aiohttp
from typing import Any

from src.config.settings import Settings
from src.exceptions.api_error import ApiError, RateLimitError
from src.exceptions.auth_exception import AuthException
from src.exceptions.mfa_exception import MFAException
from src.exceptions.validation_exception import ValidationException
from src.models.auth import AuthResponse, MFATokenRequest, MFAVerifyRequest, TokenResponse
from src.utils.http_client import ApiClient


class AuthService:
    """Service for performing two-step authentication."""

    def __init__(self, settings: Settings, client: ApiClient):
        self.settings = settings
        self.client = client

    async def request_token(self) -> TokenResponse:
        payload = MFATokenRequest(
            email=self.settings.USERNAME, password=self.settings.PASSWORD
        ).model_dump()
        try:
            data = await self.client.post("/auth/token", json=payload)
        except ApiError as exc:
            if exc.status in (401, 403):
                raise AuthException(f"Authentication failed ({exc.status}): {exc.body}") from exc
            if exc.status == 422:
                raise ValidationException(f"Validation error: {exc.body}") from exc
            if exc.status == 429:
                raise AuthException("Rate limited") from exc
            raise
        return TokenResponse(**data)

    async def verify_mfa(self, mfa_token: str) -> AuthResponse:
        payload = MFAVerifyRequest(mfa_token=mfa_token, code=self.settings.MFA_CODE).model_dump()
        try:
            data = await self.client.post("/auth/mfa/verify", json=payload)
        except (ApiError, RateLimitError) as exc:
            raise MFAException("Invalid MFA code") from exc
        return AuthResponse(**data)
