from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR.parent / ".env"

class Settings(BaseSettings):
    DATABASE_URL_ASYNCPG_DRIVER: str = "sqlite+aiosqlite:///./warehouse_assistant.db"
    DATABASE_URL_PSYCOPG_DRIVER: str = "postgresql+psycopg://user:pass@localhost:5432/warehouse"
    PSYCOPG_CONNECT: str = "postgresql://user:pass@localhost:5432/warehouse"
    MINIO_URL: str = "http://minio:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    BUCKET_NAME: str = "warehouse-sops"

    SECRET_KEY: str = "changeme"
    SALT: str = "salt"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    JTI_EXPIRY_SECOND: int = 3600
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7


    REDIS_URL: str = "redis://localhost:6379/0"
    MAIL_USERNAME: str = "noreply@example.com"
    MAIL_PASSWORD: str = "password"
    MAIL_FROM: str = "noreply@example.com"
    MAIL_SERVER: str = "localhost"

    BROKER_URL: str = "redis://localhost:6379/1"
    BACKEND_URL: str = "redis://localhost:6379/2"

    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    LLM_MODEL: str = "llama3"
    OLLAMA_HOST: str = "http://localhost:11434"

    DOMAIN_NAME: str = "localhost"
    VERSION: str = "v1"

    model_config = SettingsConfigDict(env_file=ENV_PATH, extra="ignore")

Config = Settings()

#Celery config
broker_url = Config.BROKER_URL
backend_url = Config.BACKEND_URL
broker_connection_retry_on_startup = True
