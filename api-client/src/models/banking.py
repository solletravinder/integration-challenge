from pydantic import BaseModel


class BankingUpdateRequest(BaseModel):
    routing_number: str
    account_number: str


class BankingUpdateResponse(BaseModel):
    routing_masked: str
    account_masked: str
    token: str
