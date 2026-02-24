import os
from dataclasses import dataclass

from dotenv import load_dotenv

from .constants import DATA_DIR, EXPORTS_DIR, LOGS_DIR, MODELS_DIR, TRAINING_DIR

load_dotenv()


@dataclass(frozen=True)
class Settings:
    confidence_threshold: float = float(os.getenv("CONFIDENCE_THRESHOLD", "0.60"))
    camera_index: int = int(os.getenv("CAMERA_INDEX", "0"))
    db_path: str = os.getenv("DB_PATH", str(DATA_DIR / "attendance.db"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()

for required_dir in [DATA_DIR, TRAINING_DIR, MODELS_DIR, EXPORTS_DIR, LOGS_DIR]:
    required_dir.mkdir(parents=True, exist_ok=True)
