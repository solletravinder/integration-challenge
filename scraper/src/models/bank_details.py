from pydantic import BaseModel, Field, field_validator


class BankDetails(BaseModel):
    routing_number: str = Field(min_length=9, max_length=9)
    account_number: str = Field(min_length=4, max_length=17)

    @field_validator("routing_number")
    def validate_routing(cls, value: str) -> str:
        if not value.isdigit():
            raise ValueError("Routing number must contain only digits")
        return value

    @field_validator("account_number")
    def validate_account(cls, value: str) -> str:
        if not value.isdigit():
            raise ValueError("Account number must contain only digits")
        return value
