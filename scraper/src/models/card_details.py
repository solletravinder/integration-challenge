from datetime import datetime
from pydantic import BaseModel, Field, field_validator

class CardDetails(BaseModel):
    card_holder: str
    card_number: str
    expiry_month: str = Field(min_length=1, max_length=2)
    expiry_year: str = Field(min_length=2, max_length=4)
    cvc: str = Field(min_length=3, max_length=4)

    @field_validator("card_number")
    def validate_card_number(cls, value: str) -> str:
        digits = "".join(filter(str.isdigit, value))
        if len(digits) < 13 or len(digits) > 19:
            raise ValueError("Card number must be 13-19 digits")
        return value

    @field_validator("expiry_month")
    def validate_month(cls, value: str) -> str:
        if not value.isdigit() or not (1 <= int(value) <= 12):
            raise ValueError("Expiry month must be 01-12")
        return value

    @field_validator("expiry_year")
    def validate_expiry_year(cls, value: str) -> str:
        if not value.isdigit():
            raise ValueError("Expiry year must be all digits")
        year_input = int(value)
        if len(value) == 2:
            year_input += 2000
        current_year = datetime.now().year
        if not (current_year <= year_input <= current_year + 10):
            raise ValueError(f"Expiry year must be between {current_year} and {current_year + 10}")
        return value

    @field_validator("cvc")
    def validate_cvc(cls, value: str) -> str:
        if not value.isdigit() or len(value) < 3:
            raise ValueError("CVC must be at least 3 digits")
        return value
