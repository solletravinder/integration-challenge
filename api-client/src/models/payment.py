from pydantic import BaseModel


class PaymentUpdateRequest(BaseModel):
    cardholder_name: str
    card_number: str
    exp_month: int
    exp_year: int
    cvc: str


class PaymentUpdateResponse(BaseModel):
    card_brand: str
    last4: str
    exp_month: int
    exp_year: int
    token: str
