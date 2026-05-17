from __future__ import annotations

import os
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - 本地未安装依赖时仍可读取系统环境变量
    load_dotenv = None

if load_dotenv:
    load_dotenv()


BASE_DIR = Path(__file__).resolve().parent.parent


class AppConfig:
    SECRET_KEY = os.getenv("SECRET_KEY", "ilta-dev-secret")
    DATABASE = str(BASE_DIR / os.getenv("ILTA_DATABASE", "instance/ilta.sqlite3"))
    ADMIN_USERNAME = os.getenv("ILTA_ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD = os.getenv("ILTA_ADMIN_PASSWORD", "admin123")
    DEMO_MODE = os.getenv("ILTA_DEMO_MODE", "0").strip() == "1"
    JSON_AS_ASCII = False

    REQUEST_TIMEOUT = float(os.getenv("ILTA_REQUEST_TIMEOUT", "8"))
    CACHE_TTL_SECONDS = int(os.getenv("ILTA_CACHE_TTL_SECONDS", "43200"))
    URL_PREFIX = os.getenv("ILTA_URL_PREFIX", "").strip().rstrip("/")

    VESSELFINDER_API_KEY = os.getenv("VESSELFINDER_API_KEY", "")
    VESSELFINDER_CONTAINER_API_KEY = os.getenv("VESSELFINDER_CONTAINER_API_KEY", "")
    MARINETRAFFIC_API_KEY = os.getenv("MARINETRAFFIC_API_KEY", "")
    MAERSK_TRACKING_USERNAME = os.getenv("MAERSK_TRACKING_USERNAME", "")
    MAERSK_TRACKING_PASSWORD = os.getenv("MAERSK_TRACKING_PASSWORD", "")
