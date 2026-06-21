from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://postgres:diplom@localhost:5432/text_extractor"

    NER_MODEL: str = "DeepPavlov/rubert-base-cased-conversational"
    NER_CONFIDENCE_THRESHOLD: float = 0.5
    MAX_DOC_LENGTH: int = 10000

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()