import os
import secrets
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


def _simulation_days():
    try:
        return int(os.environ.get("HABITTRACK_DATE_SIMULATION_DAYS", "0"))
    except ValueError:
        return 0


class Config:
    SECRET_KEY = os.environ.get("HABITTRACK_SECRET_KEY") or secrets.token_hex(32)
    DATABASE_PATH = Path(os.environ.get("HABITTRACK_DATABASE", BASE_DIR / "habittrack.db"))
    TIMEZONE = os.environ.get("HABITTRACK_TIMEZONE", "America/Asuncion")
    # Development-only clock override. In production it is always ignored.
    # Set HABITTRACK_DATE_SIMULATION_ENABLED=true and
    # HABITTRACK_DATE_SIMULATION_DAYS to an integer such as 1 or -1.
    ENVIRONMENT = os.environ.get("HABITTRACK_ENV", "production").strip().lower()
    DEVELOPMENT_MODE = ENVIRONMENT == "development"
    DATE_SIMULATION_ENABLED = (
        DEVELOPMENT_MODE and
        os.environ.get("HABITTRACK_DATE_SIMULATION_ENABLED", "false").strip().lower() in {"1", "true", "yes", "on"}
    )
    DATE_SIMULATION_DAYS = _simulation_days()
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = False  # Local HTTP server bound to loopback only.
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 24 * 14
    MAX_CONTENT_LENGTH = 1024 * 1024
