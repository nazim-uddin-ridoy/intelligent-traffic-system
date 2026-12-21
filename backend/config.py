"""
Centralized Backend Configuration for Bangladesh Intelligent Traffic System.
Supports local dev, Vercel frontend + Azure App Service backend, and Supabase PostgreSQL.
"""
import os
from typing import List

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
MODELS_DIR = os.path.join(BASE_DIR, "models")
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
SAMPLE_VIDEOS_DIR = os.path.join(BASE_DIR, "data", "sample_videos")

# On Azure App Service with WEBSITES_ENABLE_APP_SERVICE_STORAGE=true, /home persists across restarts
_default_data_dir = (
    "/home/data"
    if os.environ.get("WEBSITE_SITE_NAME") and os.path.isdir("/home")
    else os.path.join(BASE_DIR, "data")
)
DATA_DIR = os.environ.get("TRAFFIC_DATA_DIR", _default_data_dir)
EVIDENCE_DIR = os.path.join(DATA_DIR, "evidence")
CHALLANS_DIR = os.path.join(DATA_DIR, "challans")
UPLOADS_DIR = os.path.join(DATA_DIR, "uploads")
PROCESSED_DIR = os.path.join(DATA_DIR, "processed_videos")


def ensure_runtime_dirs() -> None:
    """Create required media and runtime storage folders."""
    for folder in (
        FRONTEND_DIR,
        DATA_DIR,
        EVIDENCE_DIR,
        CHALLANS_DIR,
        UPLOADS_DIR,
        PROCESSED_DIR,
        SAMPLE_VIDEOS_DIR,
        DATASET_DIR,
    ):
        os.makedirs(folder, exist_ok=True)


def get_database_url(db_path: str | None = None) -> str:
    """
    Resolve SQLModel database connection URL.
    Uses `DATABASE_URL` env var (Supabase PostgreSQL) when provided, else local SQLite.
    """
    env_url = (os.environ.get("DATABASE_URL") or "").strip()
    if env_url and not db_path:
        if env_url.startswith("postgres://"):
            return "postgresql+psycopg://" + env_url[len("postgres://") :]
        if env_url.startswith("postgresql://"):
            return "postgresql+psycopg://" + env_url[len("postgresql://") :]
        return env_url

    target_sqlite = db_path or os.path.join(DATA_DIR, "traffic_system.db")
    os.makedirs(os.path.dirname(target_sqlite), exist_ok=True)
    return f"sqlite:///{target_sqlite}"


def get_cors_origins() -> List[str]:
    """Allowed frontend origins (Vercel production/preview domains + localhost)."""
    raw = (os.environ.get("CORS_ORIGINS") or "").strip()
    if raw:
        return [o.strip() for o in raw.split(",") if o.strip()]
    return ["*"]
