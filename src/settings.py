from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Environment settings."""

    telegram_botapi_token: str
    admin_telegram_id: int

    redis_host: str

    mongo_uri: str
    mongo_db_name: str = "myemis"

    hc_vault_url: str
    hc_vault_role_id: str
    hc_vault_secret_id: str
    hc_vault_notifier_role_id: str
    hc_vault_notifier_secret_id: str

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()