from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from dotenv import load_dotenv

load_dotenv(".env", override=True)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    USERNAME: str = Field(default="", min_length=1, description="Login username")
    PASSWORD: str = Field(default="", min_length=1, description="Login password")
    MFA_CODE: str = Field(default="1234", min_length=1, description="MFA token code")
    BASE_URL: str = Field(
        default="https://zvyhufnwclhcvmgtqxwp.supabase.co/functions/v1/api-v1",
        description="Target API base URL",
    )
    REQUEST_TIMEOUT: int = Field(default=30, description="HTTP request timeout in seconds")
    RETRIES: int = Field(default=3, ge=0, description="Maximum retry attempts for transient failures")
    BACKOFF_FACTOR: float = Field(default=1.0, ge=0.0, description="Exponential backoff factor in seconds")
    MAX_BACKOFF: float = Field(default=60.0, ge=0.0, description="Maximum backoff delay in seconds")
    LOG_LEVEL: str = Field(default="INFO", description="Logging level")
    STRUCTURED_LOGGING: bool = Field(default=False, description="Enable JSON structured logging")

    @field_validator("BASE_URL", mode="before")
    @classmethod
    def validate_url(cls, value: str) -> str:
        if isinstance(value, str):
            value = value.strip().rstrip("/")
        if not value.startswith(("http://", "https://")):
            raise ValueError(f"Invalid BASE_URL: {value!r}. Must start with http:// or https://")
        return value

    @field_validator("LOG_LEVEL", mode="before")
    @classmethod
    def validate_log_level(cls, value: str) -> str:
        if isinstance(value, str):
            value = value.strip().upper()
        valid = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if value not in valid:
            raise ValueError(f"Invalid LOG_LEVEL: {value!r}. Must be one of {valid}")
        return value
