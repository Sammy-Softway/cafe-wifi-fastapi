from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Cafe Wi-Fi Directory API"
    environment: str = "development"
    database_url: str = "sqlite:///./cafes.db"
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # Automatically reads variables from the .env file in the project root
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()
