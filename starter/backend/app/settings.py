from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    mock_mode: bool = True  # stream canned events, so the UI can be built before the agents exist
    anthropic_api_key: str = ""
    cors_origins: list[str] = ["http://localhost:5173"]


settings = Settings()
