from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "dev"
    dry_run: bool = True
    tz: str = "Asia/Shanghai"
    db_path: str = "data/app.db"
    targets_file: str = "configs/targets.yaml"

    wecom_webhook: str = ""
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""

    request_timeout: int = 15
    max_items_per_run: int = 100

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
