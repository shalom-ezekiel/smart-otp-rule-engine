from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    api_key: str = "changeme"
    database_url: str = Field(..., validation_alias="DATABASE_URL")

    # JWT
    secret_key: str = Field(..., validation_alias="SECRET_KEY")
    access_token_expire_minutes: int = 60

    # Redis
    redis_url: str = Field(..., validation_alias="REDIS_URL")

    # Gemini AI
    gemini_api_key: str = Field(..., validation_alias="GEMINI_API_KEY")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        populate_by_name=True,
    )


settings = Settings()
