from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "lab-local-rag-backend"
    api_prefix: str = "/api"

    max_upload_size_mb: int = 50
    allowed_extensions: tuple[str, ...] = (".pdf", ".docx", ".md", ".txt")

    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/1"
    task_mode: str = "queue"  # queue | eager

    @property
    def data_dir(self) -> Path:
        # backend/app/core/config.py -> parents[2] => backend/
        return Path(__file__).resolve().parents[2] / "data"

    @property
    def sqlite_path(self) -> Path:
        return self.data_dir / "state.db"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()

