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

    @pytest.mark.parametrize(
        "routing",
        ["12345678a", "1234567ab"],
    )
    def test_invalid_routing_non_digits(self, routing):
        with pytest.raises(ValueError, match="Routing number must contain only digits"):
            BankDetails(routing_number=routing, account_number="123456789")

    def test_invalid_routing_too_short(self):
        with pytest.raises(ValueError):
            BankDetails(routing_number="12345678", account_number="123456789")

    def test_invalid_routing_empty(self):
        with pytest.raises(ValueError):
            BankDetails(routing_number="", account_number="123456789")

    def test_invalid_account_too_short(self):
        with pytest.raises(ValueError):
            BankDetails(routing_number="123456789", account_number="12")

    def test_invalid_account_too_long(self):
        with pytest.raises(ValueError):
            BankDetails(
                routing_number="123456789",
                account_number="1" * 18,
            )
