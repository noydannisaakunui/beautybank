"""Pengujian keamanan dasar: CSRF, validasi upload berbahaya, dan proteksi file privat NIB (PRD 16.6)."""

from __future__ import annotations

import io
from pathlib import Path

from beautybank.extensions import db
from beautybank.models import PartnerApplication, User
from tests.conftest import get_csrf_for_client, login_as, make_valid_png_bytes


def test_csrf_blocks_unauthenticated_post_without_token(client):
    resp = client.post(
        "/masuk",
        data={"role": "penyetor", "email": "sari@test.id", "password": "Password123!"},
    )
    assert resp.status_code == 403


def test_upload_rejects_disguised_script_file(client, base_users):
    login_as(client, "sari@test.id", "Password123!", "penyetor")
    csrf = get_csrf_for_client(client)

    # File teks/HTML menyamar sebagai .png harus ditolak oleh magic-bytes validator
    fake_png = io.BytesIO(b"<script>alert('xss')</script>")
    resp = client.post(
        "/penyetor/scan",
        data={"_csrf_token": csrf, "photo": (fake_png, "jahat.png")},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 200
    assert "tidak valid" in resp.get_data(as_text=True).lower()

    # File PNG asli berhasil dianalisis dan tidak menambah poin
    ok_resp = client.post(
        "/penyetor/scan",
        data={"_csrf_token": csrf, "photo": (make_valid_png_bytes(), "botol_serum.png")},
        content_type="multipart/form-data",
    )
    assert ok_resp.status_code == 200
    assert "Keyakinan AI" in ok_resp.get_data(as_text=True)


def test_private_nib_file_blocked_for_other_users_but_allowed_for_admin(client, app, base_users):
    with app.app_context():
        nib_dir = Path(app.config["UPLOAD_ROOT"]) / "nib"
        nib_dir.mkdir(parents=True, exist_ok=True)
        (nib_dir / "secret_nib.pdf").write_bytes(b"%PDF-1.4\n% Rahasia")

        mitra = User(name="Mitra Baru", email="mitra@test.id", role="pengepul", status="pending")
        mitra.set_password("Password123!")
        db.session.add(mitra)
        db.session.flush()

        pa = PartnerApplication(
            user_id=mitra.id,
            partner_type="pengepul",
            business_name="CV Rahasia",
            pic_name="Mitra Baru",
            email="mitra@test.id",
            phone="08123",
            address="Depok",
            nib_file_path="nib/secret_nib.pdf",
        )
        db.session.add(pa)
        db.session.commit()
        app_id = pa.id

    # Tamu tidak boleh mengakses NIB (redirect login)
    assert client.get(f"/files/nib/{app_id}").status_code == 302

    # Penyetor lain mendapat 403
    login_as(client, "sari@test.id", "Password123!", "penyetor")
    assert client.get(f"/files/nib/{app_id}").status_code == 403

    # Admin boleh mengakses NIB
    csrf = get_csrf_for_client(client)
    client.post("/keluar", data={"_csrf_token": csrf})
    login_as(client, "admin@test.id", "Password123!", "admin")
    admin_resp = client.get(f"/files/nib/{app_id}")
    assert admin_resp.status_code == 200
    assert admin_resp.data.startswith(b"%PDF-1.4")
