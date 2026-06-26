import pytest
from src.models.bank_details import BankDetails
from src.models.card_details import CardDetails


class TestBankDetails:
    @pytest.mark.parametrize(
        "routing,account",
        [
            ("110000000", "0001234567890"),
            ("021000021", "9876543210123"),
        ],
    )
    def test_valid_bank_details(self, routing, account):
        details = BankDetails(routing_number=routing, account_number=account)
        assert details.routing_number == routing
        assert details.account_number == account

    def test_invalid_routing(self):
        with pytest.raises(ValueError, match="Routing number must contain only digits"):
            BankDetails(routing_number="12345678a", account_number="123456789")

    def test_invalid_account_length(self):
        with pytest.raises(ValueError):
            BankDetails(routing_number="123456789", account_number="123")
