from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    DATABASE_URL: str = "sqlite:///./sahayogi.db"
    APP_NAME: str = "Sahayogi - External Provider Agent"

settings = Settings()
