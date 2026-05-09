from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Mortgage Document Package Processor"
    database_url: str = Field(
        default="postgresql+psycopg://mortgage:mortgage@localhost:5432/mortgage"
    )
    redis_url: str = "redis://localhost:6379/0"
    s3_bucket: str = "mortgage-raw-pages"
    s3_endpoint_url: str | None = None
    aws_region: str = "us-east-1"
    local_storage_dir: str = ".storage"
    enable_llm: bool = False
    openai_model: str = "gpt-4o-mini"
    ocr_engine: str = "tesseract"
    duplicate_hash_threshold: int = 5


@lru_cache
def get_settings() -> Settings:
    return Settings()
