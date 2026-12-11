import os
from pathlib import Path
from dataclasses import dataclass
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

def path_env(key, default):
    p = Path(os.getenv(key, default))
    return p if p.is_absolute() else ROOT / p

@dataclass(frozen=True)
class Settings:
    project: str = os.getenv("GOOGLE_CLOUD_PROJECT", "")
    location: str = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
    storage_bucket: str = os.getenv("GOOGLE_CLOUD_STORAGE_BUCKET", "")
    image_model: str = os.getenv("IMAGE_MODEL", "gemini-2.5-flash-image")
    veo_model: str = os.getenv("VEO_MODEL", "veo-3.1-generate-001")
    duration: int = int(os.getenv("VIDEO_DURATION_SECONDS", "8"))
    aspect: str = os.getenv("VIDEO_ASPECT_RATIO", "9:16")
    resolution: str = os.getenv("VIDEO_RESOLUTION", "720p")
    image_aspect: str = os.getenv("IMAGE_ASPECT_RATIO", "9:16")
    image_size: str = os.getenv("IMAGE_SIZE", "1K")
    poll_seconds: int = int(os.getenv("POLL_INTERVAL_SECONDS", "20"))
    timeout: int = int(os.getenv("OPERATION_TIMEOUT_SECONDS", "1800"))
    max_ideas: int = int(os.getenv("MAX_IDEAS_PER_DAY", "10"))
    max_images: int = int(os.getenv("MAX_IMAGE_GENERATIONS_PER_DAY", "4"))
    max_videos: int = int(os.getenv("MAX_VIDEO_GENERATIONS_PER_DAY", "2"))
    max_attempts: int = int(os.getenv("MAX_VIDEO_ATTEMPTS_PER_DAY", "3"))
    daily_budget: float = float(os.getenv("MAX_DAILY_SPEND_USD", "5"))
    image_cost: str = os.getenv("ESTIMATED_IMAGE_COST_USD", "").strip()
    video_cost: str = os.getenv("ESTIMATED_VIDEO_COST_USD", "").strip()
    allow_unpriced: bool = os.getenv("ALLOW_UNPRICED_GENERATION", "false").lower() == "true"
    output: Path = path_env("OUTPUT_DIR", "output")
    logs: Path = path_env("LOG_DIR", "logs")
    db: Path = path_env("STATE_DB", "state/pipeline.sqlite3")
    yt_secrets: Path = path_env("YOUTUBE_CLIENT_SECRETS_FILE", "client_secrets.json")
    yt_token: Path = path_env("YOUTUBE_TOKEN_FILE", "token.json")
    yt_category: str = os.getenv("YOUTUBE_CATEGORY_ID", "22")
    yt_tags: tuple = tuple(x.strip() for x in os.getenv(
        "YOUTUBE_DEFAULT_TAGS", "miniature world,tiny factory,miniature diorama,AI shorts,satisfying"
    ).split(",") if x.strip())

settings = Settings()
for folder in (settings.output, settings.logs, settings.db.parent):
    folder.mkdir(parents=True, exist_ok=True)
