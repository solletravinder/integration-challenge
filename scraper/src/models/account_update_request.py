from pydantic import BaseModel
from .bank_details import BankDetails
from .card_details import CardDetails


class AccountUpdateRequest(BaseModel):
    bank_details: BankDetails
    card_details: CardDetails
