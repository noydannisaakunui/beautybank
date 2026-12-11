"""Fixture pytest bersama untuk pengujian otomatis Beauty Bank."""

from __future__ import annotations

import io
import shutil
from pathlib import Path

import pytest

from beautybank import create_app
from beautybank.constants import ROLE_ADMIN, ROLE_BRAND, ROLE_PENGEPUL, ROLE_PENYETOR
from beautybank.extensions import db
from beautybank.models import BrandProfile, CollectorProfile, Location, User


@pytest.fixture
def app(tmp_path: Path):
    application = create_app("testing")
    application.config["UPLOAD_ROOT"] = tmp_path / "uploads"
    application.config["UPLOAD_ROOT"].mkdir(parents=True, exist_ok=True)
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()
    if (tmp_path / "uploads").exists():
        shutil.rmtree(tmp_path / "uploads", ignore_errors=True)


@pytest.fixture
def client(app):
    return app.test_client()


def get_csrf_for_client(client) -> str:
    """Ambil token CSRF aktif dari halaman beranda agar request POST/PATCH lolos validasi CSRF."""
    resp = client.get("/", follow_redirects=True)
    html = resp.get_data(as_text=True)
    marker = 'meta name="csrf-token" content="'
    idx = html.find(marker)
    assert idx != -1, "CSRF meta tag tidak ditemukan"
    start = idx + len(marker)
    end = html.find('"', start)
    return html[start:end]


def login_as(client, email: str, password: str, role: str):
    token = get_csrf_for_client(client)
    return client.post(
        "/masuk",
        data={
            "_csrf_token": token,
            "role": role,
            "email": email,
            "password": password,
        },
        follow_redirects=False,
    )


def make_valid_png_bytes() -> io.BytesIO:
    return io.BytesIO(b"\x89PNG\r\n\x1a\n" + b"\x00" * 64)


def make_valid_pdf_bytes() -> io.BytesIO:
    return io.BytesIO(b"%PDF-1.4\n% Sample NIB\n")


@pytest.fixture
def base_users(app):
    """Buat 4 akun dasar (Penyetor, Pengepul aktif, Brand aktif, Admin) dan 1 lokasi aktif."""
    with app.app_context():
        penyetor = User(name="Sari", email="sari@test.id", role=ROLE_PENYETOR, status="active")
        penyetor.set_password("Password123!")

        pengepul = User(name="Budi", email="pengepul@test.id", role=ROLE_PENGEPUL, status="active")
        pengepul.set_password("Password123!")

        brand_user = User(name="Nadia", email="brand@test.id", role=ROLE_BRAND, status="active")
        brand_user.set_password("Password123!")

        admin = User(name="Admin", email="admin@test.id", role=ROLE_ADMIN, status="active")
        admin.set_password("Password123!")

        loc = Location(
            name="Drop-box Rektorat",
            address="Kampus UI",
            lat=-6.3679,
            lng=106.8271,
            accepted_materials_csv="PET,HDPE,PP,Kaca,Aluminium",
            status="Aktif",
        )

        db.session.add_all([penyetor, pengepul, brand_user, admin, loc])
        db.session.flush()

        db.session.add(
            CollectorProfile(
                user_id=pengepul.id,
                business_name="CV Hijau Lestari",
                pic_name="Budi",
                accepted_materials_csv="PET,HDPE,PP,Kaca,Aluminium",
            )
        )
        db.session.add(
            BrandProfile(
                user_id=brand_user.id,
                brand_name="Merek A",
                contact_email="brand@test.id",
                is_active=True,
            )
        )
        db.session.commit()

        return {
            "penyetor_id": penyetor.id,
            "pengepul_id": pengepul.id,
            "brand_user_id": brand_user.id,
            "brand_profile_id": brand_user.brand_profile.id,
            "admin_id": admin.id,
            "location_id": loc.id,
        }
