import aiohttp
from typing import Any

from src.config.settings import Settings
from src.exceptions.api_error import ApiError
from src.exceptions.auth_exception import AuthException
from src.exceptions.validation_exception import ValidationException
from src.models.banking import BankingUpdateRequest, BankingUpdateResponse
from src.models.payment import PaymentUpdateRequest, PaymentUpdateResponse
from src.utils.http_client import ApiClient


class AccountService:
    """Service for updating banking and payment details."""

    def __init__(self, settings: Settings, client: ApiClient, token: str):
        self.settings = settings
        self.client = client
        self.token = token

    async def update_banking(self, routing_number: str, account_number: str) -> BankingUpdateResponse:
        payload = BankingUpdateRequest(
            routing_number=routing_number, account_number=account_number
        ).model_dump()
        try:
            data = await self.client.put("/account/banking", json=payload, headers={"Authorization": f"Bearer {self.token}"})
        except ApiError as exc:
            if exc.status in (401, 403):
                raise AuthException(f"Unauthorized ({exc.status}): {exc.body}") from exc
            if exc.status == 422:
                raise ValidationException(f"Validation error: {exc.body}") from exc
            if exc.status == 429:
                raise AuthException("Rate limited") from exc
            if exc.status >= 500:
                raise AuthException(f"Server error {exc.status}") from exc
            raise
        return BankingUpdateResponse(**data)

    async def update_payment(
        self,
        cardholder_name: str,
        card_number: str,
        exp_month: int,
        exp_year: int,
        cvc: str,
    ) -> PaymentUpdateResponse:
        payload = PaymentUpdateRequest(
            cardholder_name=cardholder_name,
            card_number=card_number,
            exp_month=exp_month,
            exp_year=exp_year,
            cvc=cvc,
        ).model_dump()
        try:
            data = await self.client.put("/account/payment", json=payload, headers={"Authorization": f"Bearer {self.token}"})
        except ApiError as exc:
            if exc.status in (401, 403):
                raise AuthException(f"Unauthorized ({exc.status}): {exc.body}") from exc
            if exc.status == 422:
                raise ValidationException(f"Validation error: {exc.body}") from exc
            if exc.status == 429:
                raise AuthException("Rate limited") from exc
            if exc.status >= 500:
                raise AuthException(f"Server error {exc.status}") from exc
            raise
        return PaymentUpdateResponse(**data)
