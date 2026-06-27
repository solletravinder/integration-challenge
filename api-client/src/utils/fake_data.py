import random
from datetime import datetime

from src.models.banking import BankingUpdateRequest
from src.models.payment import PaymentUpdateRequest


def _routing_number() -> str:
    return "".join(str(random.randint(0, 9)) for _ in range(9))


def _account_number() -> str:
    length = random.randint(4, 17)
    return "".join(str(random.randint(0, 9)) for _ in range(length))


def _luhn_card_number() -> str:
    prefix = "4"
    digits = [int(d) for d in prefix] + [random.randint(0, 9) for _ in range(14)]
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2 == 0:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    check = (10 - (total % 10)) % 10
    digits.append(check)
    return "".join(str(d) for d in digits)


def _expiry() -> tuple[int, int]:
    month = random.randint(1, 12)
    year = random.randint(datetime.now().year + 1, datetime.now().year + 5)
    return month, year


def _cvc() -> str:
    length = random.randint(3, 4)
    return f"{random.randint(0, 10 ** length - 1):0{length}d}"


def _cardholder_name() -> str:
    return "Integration Test"


def generate_banking_request() -> BankingUpdateRequest:
    return BankingUpdateRequest(
        routing_number=_routing_number(),
        account_number=_account_number(),
    )


def generate_payment_request() -> PaymentUpdateRequest:
    month, year = _expiry()
    return PaymentUpdateRequest(
        cardholder_name=_cardholder_name(),
        card_number=_luhn_card_number(),
        exp_month=month,
        exp_year=year,
        cvc=_cvc(),
    )
