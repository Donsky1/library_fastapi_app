import os

from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_PATH = os.path.join(os.path.dirname(__file__), "..", "..", ".env")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_PATH, env_file_encoding="utf-8")

    database_url: str
    database_sync_url: str
    project_name: str

    # security
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 15

    API_V1_STR: str = "/api/v1"


settings = Settings()
