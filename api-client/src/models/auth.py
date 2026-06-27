from pydantic import BaseModel


class MFATokenRequest(BaseModel):
    email: str
    password: str


class MFAVerifyRequest(BaseModel):
    mfa_token: str
    code: str


class TokenResponse(BaseModel):
    mfa_required: bool
    mfa_token: str | None = None
    message: str | None = None


class AuthResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    refresh_token: str
