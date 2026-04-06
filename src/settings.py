from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Environment settings."""

    telegram_botapi_token: str

    redis_host: str
    redis_password: str

    mongo_uri: str
    mongo_db_name: str = "myemis"

    hc_vault_url: str
    hc_vault_root_token: str

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
