import random
from datetime import datetime
from src.models.bank_details import BankDetails
from src.models.card_details import CardDetails


def generate_routing_number() -> str:
    return "".join(str(random.randint(0, 9)) for _ in range(9))


def generate_account_number() -> str:
    length = random.randint(4, 17)
    return "".join(str(random.randint(0, 9)) for _ in range(length))


def generate_luhn_card_number() -> str:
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


def generate_expiry() -> tuple[str, str]:
    month = f"{random.randint(1, 12):02d}"
    year = f"{random.randint(datetime.now().year + 1, datetime.now().year + 5)}"
    return month, year


def generate_cvc() -> str:
    length = random.randint(3, 4)
    return f"{random.randint(0, 10**length - 1):0{length}d}"


def generate_bank_details() -> BankDetails:
    return BankDetails(
        routing_number=generate_routing_number(),
        account_number=generate_account_number(),
    )


def generate_card_details() -> CardDetails:
    month, year = generate_expiry()
    return CardDetails(
        card_holder="Integration Test",
        card_number=generate_luhn_card_number(),
        expiry_month=month,
        expiry_year=year,
        cvc=generate_cvc(),
    )


def generate_test_data() -> tuple[BankDetails, CardDetails]:
    return generate_bank_details(), generate_card_details()
