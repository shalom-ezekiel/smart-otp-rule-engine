from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    api_key: str = "changeme"
    database_url: str ="postgresql+asyncpg://postgres:sasadada@localhost:5433/automation"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
