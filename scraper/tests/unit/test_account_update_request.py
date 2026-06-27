import pytest
from src.models.account_update_request import AccountUpdateRequest
from src.models.bank_details import BankDetails
from src.models.card_details import CardDetails


def test_valid_account_update_request():
    req = AccountUpdateRequest(
        bank_details=BankDetails(
            routing_number="110000000",
            account_number="0001234567890",
        ),
        card_details=CardDetails(
            card_holder="Test User",
            card_number="4111111111111111",
            expiry_month="12",
            expiry_year="30",
            cvc="123",
        ),
    )
    assert req.bank_details.routing_number == "110000000"
    assert req.card_details.card_number == "4111111111111111"
    assert isinstance(req.model_dump(), dict)
