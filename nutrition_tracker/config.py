"""Settings read from environment variables. No secrets are stored in code."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "instance" / "nutrition.db"


def load_config():
    """Read settings when the app is created, so tests can override them."""
    return {
        "SECRET_KEY": os.environ.get("SECRET_KEY"),
        "DB_PATH": os.environ.get("NUTRITION_DB_PATH", str(DEFAULT_DB_PATH)),
        "SCHEMA_PATH": str(BASE_DIR / "schema.sql"),
        "SESSION_COOKIE_HTTPONLY": True,
        "SESSION_COOKIE_SAMESITE": "Lax",
        "MAX_CONTENT_LENGTH": 64 * 1024,
    }
