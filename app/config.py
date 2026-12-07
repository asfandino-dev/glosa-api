from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str
    gemini_model: str = "gemini-3.5-flash-lite"
    api_secret_key: str

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()