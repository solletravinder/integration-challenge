import pytest
from src.utils.fake_data import (
    generate_routing_number,
    generate_account_number,
    generate_luhn_card_number,
    generate_expiry,
    generate_cvc,
    generate_test_data,
)
from src.models.bank_details import BankDetails
from src.models.card_details import CardDetails


def test_generate_routing_number():
    value = generate_routing_number()
    assert len(value) == 9
    assert value.isdigit()


def test_generate_account_number():
    value = generate_account_number()
    assert 4 <= len(value) <= 17
    assert value.isdigit()


def test_generate_luhn_card_number():
    number = generate_luhn_card_number()
    digits = [int(d) for d in number]
    assert 13 <= len(digits) <= 19
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    assert total % 10 == 0


def test_generate_expiry():
    month, year = generate_expiry()
    assert 1 <= int(month) <= 12
    assert int(year) > 0


def test_generate_cvc():
    cvc = generate_cvc()
    assert 3 <= len(cvc) <= 4
    assert cvc.isdigit()


def test_generate_test_data():
    bank, card = generate_test_data()
    assert isinstance(bank, BankDetails)
    assert isinstance(card, CardDetails)
    assert len(bank.routing_number) == 9
    assert 4 <= len(bank.account_number) <= 17
    assert 1 <= int(card.expiry_month) <= 12
