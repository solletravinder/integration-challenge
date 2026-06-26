from dotenv import load_dotenv
from urllib.parse import urlparse

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv(".env", override=True)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    USERNAME: str = Field(
        default="",
        min_length=1,
        description="Login username",
    )
    PASSWORD: str = Field(
        default="",
        min_length=1,
        description="Login password",
    )
    MFA_CODE: str = Field(
        default="",
        min_length=1,
        description="MFA token code",
    )
    BASE_URL: str = Field(
        default="https://marketplace.dev-challenge.com",
        description="Target application URL",
    )
    HEADLESS: bool = Field(
        default=True,
        description="Launch browser in headless mode",
    )

    @field_validator("BASE_URL", mode="before")
    @classmethod
    def validate_url(cls, value: str) -> str:
        if isinstance(value, str):
            value = value.strip().rstrip("/")
        parsed = urlparse(value)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError(
                f"Invalid BASE_URL: {value!r}. Must start with http:// or https://"
            )
        return value

    @field_validator("HEADLESS", mode="before")
    @classmethod
    def parse_headless(cls, value: str | bool) -> bool:
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            return value.lower() not in {"0", "false", "no", "off"}
        return bool(value)
