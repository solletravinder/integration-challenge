import pytest
from datetime import datetime
from src.models.card_details import CardDetails


class TestCardDetails:
    def test_valid_card(self):
        card = CardDetails(
            card_holder="Jane Doe",
            card_number="4111111111111111",
            expiry_month="12",
            expiry_year="30",
            cvc="123",
        )
        assert card.card_holder == "Jane Doe"
        assert card.expiry_month == "12"

    @pytest.mark.parametrize(
        "number",
        [
            "4111111111111111",
            "4012888888881881",
            "4222222222222",
            "5555555555554444",
            "5105105105105100",
        ],
    )
    def test_valid_card_numbers(self, number):
        card = CardDetails(
            card_holder="T",
            card_number=number,
            expiry_month="01",
            expiry_year=str(datetime.now().year + 1),
            cvc="123",
        )
        assert card.card_number == number

    @pytest.mark.parametrize(
        "number",
        [
            "411111111111",
            "41111111111111111111",
            "abcdef",
            "",
        ],
    )
    def test_invalid_card_number(self, number):
        with pytest.raises(ValueError, match="Card number must be 13-19 digits"):
            CardDetails(
                card_holder="T",
                card_number=number,
                expiry_month="01",
                expiry_year="30",
                cvc="123",
            )

    @pytest.mark.parametrize(
        "month",
        ["00", "13", "1a"],
    )
    def test_invalid_expiry_month(self, month):
        with pytest.raises(ValueError, match="Expiry month must be 01-12"):
            CardDetails(
                card_holder="T",
                card_number="4111111111111111",
                expiry_month=month,
                expiry_year="30",
                cvc="123",
            )

    def test_expiry_month_bounds(self):
        CardDetails(
            card_holder="T",
            card_number="4111111111111111",
            expiry_month="01",
            expiry_year="30",
            cvc="123",
        )
        CardDetails(
            card_holder="T",
            card_number="4111111111111111",
            expiry_month="12",
            expiry_year="30",
            cvc="123",
        )
        with pytest.raises(ValueError):
            CardDetails(
                card_holder="T",
                card_number="4111111111111111",
                expiry_month="00",
                expiry_year="30",
                cvc="123",
            )

    def test_expiry_year_two_digits(self):
        current = datetime.now().year
        card = CardDetails(
            card_holder="T",
            card_number="4111111111111111",
            expiry_month="01",
            expiry_year=str(current % 100),
            cvc="123",
        )
        assert card.expiry_year == str(current % 100)

    def test_expiry_year_out_of_range(self):
        current = datetime.now().year
        with pytest.raises(ValueError, match="Expiry year must be between"):
            CardDetails(
                card_holder="T",
                card_number="4111111111111111",
                expiry_month="01",
                expiry_year=str(current - 1),
                cvc="123",
            )
        with pytest.raises(ValueError, match="Expiry year must be between"):
            CardDetails(
                card_holder="T",
                card_number="4111111111111111",
                expiry_month="01",
                expiry_year=str(current + 11),
                cvc="123",
            )

    @pytest.mark.parametrize("cvc", ["1a2", "abcd"])
    def test_invalid_cvc(self, cvc):
        with pytest.raises(ValueError, match="CVC must be at least 3 digits"):
            CardDetails(
                card_holder="T",
                card_number="4111111111111111",
                expiry_month="01",
                expiry_year="30",
                cvc=cvc,
            )

    def test_valid_cvc_lengths(self):
        CardDetails(
            card_holder="T",
            card_number="4111111111111111",
            expiry_month="01",
            expiry_year="30",
            cvc="123",
        )
        CardDetails(
            card_holder="T",
            card_number="4111111111111111",
            expiry_month="01",
            expiry_year="30",
            cvc="1234",
        )
