"""Application factory Beauty Bank (Python Flask + SQLAlchemy)."""

from __future__ import annotations

import os
from pathlib import Path

from flask import Flask, g, render_template

from beautybank.constants import ROLE_PENYETOR
from beautybank.extensions import db
from beautybank.services.points import ensure_default_point_rates, get_user_balance
from beautybank.utils.auth import load_current_user
from beautybank.utils.csrf import get_csrf_token, validate_csrf_if_needed
from beautybank.utils.formatting import (
    format_date_id,
    format_datetime_id,
    format_number_id,
    format_weight_id,
    status_badge_class,
)
from config import CONFIG_MAP, DATA_DIR, IS_VERCEL


def create_app(config_name: str | None = None) -> Flask:
    """Bangun dan konfigurasi instance Flask Beauty Bank."""
    app = Flask(
        __name__,
        instance_relative_config=True,
        instance_path=str(DATA_DIR) if IS_VERCEL else None,
    )

    default_env = "production" if IS_VERCEL else "development"
    env_name = config_name or os.environ.get("FLASK_ENV", default_env)
    app.config.from_object(CONFIG_MAP.get(env_name, CONFIG_MAP["development"]))

    # Pastikan folder instance & upload tersedia
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    Path(app.config["UPLOAD_ROOT"]).mkdir(parents=True, exist_ok=True)

    # PostgreSQL di serverless: cek koneksi dulu & matikan prepared statement (aman untuk pooler)
    if app.config["SQLALCHEMY_DATABASE_URI"].startswith("postgresql"):
        app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
            "pool_pre_ping": True,
            "connect_args": {"prepare_threshold": None},
        }

    # Inisialisasi database
    db.init_app(app)

    # Daftarkan filter Jinja2 agar template tetap bersih dan mudah dibaca
    app.jinja_env.filters["date_id"] = format_date_id
    app.jinja_env.filters["datetime_id"] = format_datetime_id
    app.jinja_env.filters["num_id"] = format_number_id
    app.jinja_env.filters["weight_id"] = format_weight_id
    app.jinja_env.filters["badge_class"] = status_badge_class

    # Hook permintaan: muat user sesi dan validasi CSRF
    @app.before_request
    def _before_request():
        load_current_user()
        validate_csrf_if_needed()

    # Context processor global untuk semua template
    @app.context_processor
    def _inject_template_globals():
        user = getattr(g, "current_user", None)
        user_balance = get_user_balance(user.id) if (user and user.role == ROLE_PENYETOR) else None
        return {
            "current_user": user,
            "nav_point_balance": user_balance,
            "csrf_token": get_csrf_token,
        }

    # Daftarkan semua Blueprint domain
    from beautybank.blueprints.admin import admin_bp
    from beautybank.blueprints.api_v1 import api_v1_bp
    from beautybank.blueprints.auth import auth_bp
    from beautybank.blueprints.brand import brand_bp
    from beautybank.blueprints.files import files_bp
    from beautybank.blueprints.pengepul import pengepul_bp
    from beautybank.blueprints.penyetor import penyetor_bp
    from beautybank.blueprints.public import public_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(penyetor_bp)
    app.register_blueprint(pengepul_bp)
    app.register_blueprint(brand_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(files_bp)
    app.register_blueprint(api_v1_bp)

    # Halaman error yang ramah pengguna
    @app.errorhandler(403)
    def _forbidden(error):
        return render_template("errors/error.html", code=403, title="Akses Ditolak", message=str(error)), 403

    @app.errorhandler(404)
    def _not_found(_error):
        return (
            render_template(
                "errors/error.html",
                code=404,
                title="Halaman Tidak Ditemukan",
                message="Halaman atau data yang Anda cari tidak tersedia.",
            ),
            404,
        )

    # Buat tabel & tarif awal (BR-04) jika belum ada
    with app.app_context():
        db.create_all()
        ensure_default_point_rates()

    if app.config["SEED_DEMO"]:
        from scripts.seed_dev import seed_development_data

        seed_development_data(app)

    return app
