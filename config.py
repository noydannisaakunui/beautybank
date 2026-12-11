"""Konfigurasi aplikasi Beauty Bank per environment (development, testing, production)."""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class BaseConfig:
    """Konfigurasi dasar yang dipakai semua environment."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-beautybank-secret-key-ubah-di-produksi")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Lokasi penyimpanan file upload privat (di luar folder static agar tidak bisa diakses publik langsung)
    UPLOAD_ROOT = BASE_DIR / "instance" / "uploads"
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # Maksimal 5 MB per request

    # Pengaturan cookie sesi
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = False
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 24 * 7  # 7 hari bila "Ingat saya" aktif

    # Pengaturan integrasi eksternal (opsional)
    SMTP_HOST = os.environ.get("SMTP_HOST", "")
    SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
    SMTP_USER = os.environ.get("SMTP_USER", "")
    SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
    SMTP_FROM = os.environ.get("SMTP_FROM", "noreply@beautybank.local")

    AI_SCAN_ENDPOINT = os.environ.get("AI_SCAN_ENDPOINT", "")
    AI_SCAN_API_KEY = os.environ.get("AI_SCAN_API_KEY", "")
    FAQ_LLM_ENDPOINT = os.environ.get("FAQ_LLM_ENDPOINT", "")
    FAQ_LLM_API_KEY = os.environ.get("FAQ_LLM_API_KEY", "")

    # Proteksi CSRF aktif secara default
    WTF_CSRF_ENABLED = True


class DevelopmentConfig(BaseConfig):
    """Konfigurasi untuk pengembangan lokal."""

    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{BASE_DIR / 'instance' / 'beautybank_dev.db'}",
    )


class TestingConfig(BaseConfig):
    """Konfigurasi untuk pengujian otomatis (database SQLite in-memory)."""

    TESTING = True
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    UPLOAD_ROOT = BASE_DIR / "instance" / "test_uploads"


class ProductionConfig(BaseConfig):
    """Konfigurasi produksi (SECRET_KEY & DATABASE_URL diset lewat environment)."""

    DEBUG = False
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "true").lower() == "true"
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{BASE_DIR / 'instance' / 'beautybank_prod.db'}",
    )


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
