from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_name: str
    database_hostname: str
    database_port: int
    database_username: str
    database_password: str

    redis_host: str
    redis_port: int

    secret_key: str
    algorithm: str
    access_token_expire_minutes: int
    password_reset_token_expire_minutes: int

    gemini_api_key: str
    gemini_model: str

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

settings = Settings()
