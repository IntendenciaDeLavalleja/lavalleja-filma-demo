import os
from datetime import timedelta
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy.engine import URL

_BASE_DIR = Path(__file__).resolve().parent.parent
_DOTENV_PATH = _BASE_DIR / '.env'

# Load backend/.env when present without overriding injected env vars.
load_dotenv(_DOTENV_PATH, override=False)

# ─────────────────────────────────────────────────────────────────────────────
# Lavalleja Filma – Backend configuration
# Pattern inherited from sample-backend (Boilerplate).
# ─────────────────────────────────────────────────────────────────────────────


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {'1', 'true', 'yes', 'on'}


def _normalize_origin(value: str | None) -> str:
    if not value:
        return ''
    return value.strip().strip('"').strip("'").rstrip('/')


def _parse_cors_origins(
    raw_value: str | None,
    fallback: tuple[str, ...],
) -> tuple[str, ...]:
    candidates = raw_value.split(',') if raw_value else fallback
    normalized: list[str] = []
    seen: set[str] = set()

    for item in candidates:
        origin = _normalize_origin(item)
        if not origin:
            continue
        key = origin.lower()
        if key in seen:
            continue
        seen.add(key)
        normalized.append(origin)

    return tuple(normalized) or fallback


def _database_uri() -> str | URL:
    uri = os.environ.get('DATABASE_URL') or os.environ.get('DATABASE_URI')
    if uri:
        return uri
    host = os.environ.get('MARIADB_HOST')
    if not host:
        return 'sqlite:///lavalleja_filma.db'
    return URL.create(
        'mariadb+mariadbconnector',
        username=os.environ['MARIADB_USER'],
        password=os.environ['MARIADB_PASSWORD'],
        host=host,
        database=os.environ['MARIADB_DATABASE'],
    )


class Config:
    ENV_NAME = (os.environ.get('FLASK_ENV') or 'production').strip().lower()
    SECRET_KEY = (
        os.environ.get('SECRET_KEY')
        or 'change-me-in-production-please'
    )
    SQLALCHEMY_DATABASE_URI = _database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {'pool_pre_ping': True}

    # JWT
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or SECRET_KEY
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)
    JWT_TOKEN_LOCATION = ['headers']
    JWT_HEADER_NAME = 'Authorization'
    JWT_HEADER_TYPE = 'Bearer'

    # Mail
    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'localhost')
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USE_TLS = _as_bool(os.environ.get('MAIL_USE_TLS'), default=True)
    MAIL_USE_SSL = _as_bool(os.environ.get('MAIL_USE_SSL'))
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = (
        os.environ.get('MAIL_DEFAULT_SENDER')
        or 'noreply@lavallejafilma.local'
    )
    FILMA_NOTIFICATIONS_EMAIL = os.environ.get('FILMA_NOTIFICATIONS_EMAIL')

    # App identity
    APP_NAME = os.environ.get('APP_NAME', 'Lavalleja Filma')
    FRONTEND_URL = _normalize_origin(
        os.environ.get('FRONTEND_URL')
    )

    # MinIO / object storage
    MINIO_ENDPOINT = (os.environ.get('MINIO_ENDPOINT') or '').strip()
    MINIO_ACCESS_KEY = (os.environ.get('MINIO_ACCESS_KEY') or '').strip()
    MINIO_SECRET_KEY = (os.environ.get('MINIO_SECRET_KEY') or '').strip()
    MINIO_SECURE = _as_bool(os.environ.get('MINIO_SECURE'), default=False)
    MINIO_BUCKET_NAME = (
        os.environ.get('MINIO_BUCKET_NAME')
        or 'lavalleja-filma-uploads'
    ).strip()
    MINIO_PUBLIC_URL = _normalize_origin(os.environ.get('MINIO_PUBLIC_URL'))
    MINIO_REGION = (os.environ.get('MINIO_REGION') or '').strip() or None

    # WTF / CSRF (admin HTML panel)
    WTF_CSRF_SECRET_KEY = os.environ.get('WTF_CSRF_SECRET_KEY') or SECRET_KEY

    # Session security (admin HTML panel uses server-side sessions)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = _as_bool(
        os.environ.get('SESSION_COOKIE_SECURE'),
        default=not _as_bool(os.environ.get('FLASK_DEBUG')),
    )
    PERMANENT_SESSION_LIFETIME = 3600  # 1 hour admin session

    # Redis (optional – for rate limiting)
    REDIS_URL = os.environ.get('REDIS_URL') or 'memory://'
    RATELIMIT_STORAGE_URI = (
        os.environ.get('RATELIMIT_STORAGE_URI')
        or REDIS_URL
    )

    # CORS – origins loaded exclusively from env vars; no hardcoded fallback.
    # CORS validates the request *origin*, not the backend path.
    # Flask-CORS is initialized globally so every endpoint is covered.
    CORS_ORIGINS_RAW = os.environ.get('CORS_ORIGINS')
    _frontend_fallback = (FRONTEND_URL,) if FRONTEND_URL else ()
    CORS_ALLOWED_ORIGINS = list(
        _parse_cors_origins(CORS_ORIGINS_RAW, _frontend_fallback)
    )
    CORS_ALLOW_HEADERS = (
        'Authorization',
        'Content-Type',
        'X-Requested-With',
    )
    CORS_METHODS = (
        'GET',
        'POST',
        'PUT',
        'PATCH',
        'DELETE',
        'OPTIONS',
    )
    CORS_SUPPORTS_CREDENTIALS = True
