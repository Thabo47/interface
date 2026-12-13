from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Veri-Fi"
    environment: str = "development"
    debug: bool = False
    database_url: str
    auth_secret_key: str = Field(min_length=32)
    auth_algorithm: str = "HS256"
    access_token_expire_minutes: int = Field(default=30, gt=0)
    cors_origins: list[str] = ["http://localhost:5173"]
    upload_max_bytes: int = Field(default=10 * 1024 * 1024, gt=0)
    upload_storage_root: str = "./storage/documents"
    tesseract_cmd: str = "tesseract"
    ocr_debug_root: str = "./storage/ocr-debug"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @field_validator("auth_secret_key")
    @classmethod
    def reject_example_secret(cls, value: str) -> str:
        if value == "REPLACE_WITH_A_LONG_RANDOM_SECRET":
            raise ValueError("AUTH_SECRET_KEY must be replaced with a random secret")
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

