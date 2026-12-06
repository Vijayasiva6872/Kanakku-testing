"""App settings. Every secret comes from environment variables, never from code."""
import os
from datetime import timedelta


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")

    DB_HOST = os.environ.get("DB_HOST", "localhost")
    DB_PORT = int(os.environ.get("DB_PORT", "3306"))
    DB_NAME = os.environ.get("DB_NAME", "employee_db")
    DB_USER = os.environ.get("DB_USER", "")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "")

    # Session cookie safety
    SESSION_COOKIE_HTTPONLY = True          # JavaScript cannot read the cookie
    SESSION_COOKIE_SAMESITE = "Lax"         # blocks most cross-site requests
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "false").lower() == "true"  # set true once HTTPS is on
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)  # auto logout after 30 min idle

    WTF_CSRF_TIME_LIMIT = None              # CSRF token valid for the whole session
    EMPLOYEES_PER_PAGE = 10
    TESTING = False


class TestConfig(Config):
    """Used by pytest. No real database is needed."""
    TESTING = True
    SECRET_KEY = "test-only-secret"
    WTF_CSRF_ENABLED = False
