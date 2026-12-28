from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    service_dir: Path = Path(__file__).resolve().parents[2]


settings = Settings()
DATA_DIR = settings.service_dir / "data"
DB_PATH = settings.service_dir / "idol.db"
