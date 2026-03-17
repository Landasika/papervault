from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    APP_NAME: str = 'PaperVault API'
    APP_ENV: str = 'dev'
    APP_HOST: str = '0.0.0.0'
    APP_PORT: int = 8000

    DATABASE_URL: str = 'postgresql+psycopg://papervault:papervault@db:5432/papervault'
    STORAGE_PATH: str = '/app/storage/papers'
    API_PREFIX: str = '/api/v1'
    API_TOKEN: str = ''


settings = Settings()
