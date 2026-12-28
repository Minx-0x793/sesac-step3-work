from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = next((d / ".env" for d in (ROOT, *ROOT.parents) if (d / ".env").is_file()), None)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_PATH, env_file_encoding="utf-8", extra="ignore")
    upstage_api_key: SecretStr | None = None
    service_dir: Path = ROOT


settings = Settings()
DATA_DIR = settings.service_dir / "data"
DB_PATH = settings.service_dir / "idol.db"
PHOTO_DIR = settings.service_dir / "photos"
