"""Pengujian FR-01: Registrasi, Login, Kemitraan (pending/approved), dan Reset Sandi (PRD 16.1)."""

from __future__ import annotations

from datetime import timedelta

from beautybank.extensions import db
from beautybank.models import PartnerApplication, PasswordResetToken, User, utc_now
from tests.conftest import get_csrf_for_client, login_as, make_valid_pdf_bytes


def test_register_penyetor_and_reject_duplicate_and_mismatch(client, app):
    token = get_csrf_for_client(client)

    # Password tidak sama ditolak
    resp = client.post(
        "/daftar",
        data={
            "_csrf_token": token,
            "role": "penyetor",
            "name": "Ani",
            "email": "ani@test.id",
            "password": "Password123!",
            "password_confirm": "Berbeda123!",
            "agree_terms": "1",
        },
    )
    assert resp.status_code == 200
    assert "Konfirmasi kata sandi tidak sama" in resp.get_data(as_text=True)

    # Registrasi valid
    resp = client.post(
        "/daftar",
        data={
            "_csrf_token": token,
            "role": "penyetor",
            "name": "Ani",
            "email": "ani@test.id",
            "password": "Password123!",
            "password_confirm": "Password123!",
            "agree_terms": "1",
        },
    )
    assert resp.status_code == 302
    assert "/penyetor/dashboard" in resp.headers["Location"]

    # Logout lalu coba email duplikat -> ditolak
    logout_token = get_csrf_for_client(client)
    client.post("/keluar", data={"_csrf_token": logout_token})
    token = get_csrf_for_client(client)
    resp = client.post(
        "/daftar",
        data={
            "_csrf_token": token,
            "role": "penyetor",
            "name": "Ani 2",
            "email": "ani@test.id",
            "password": "Password123!",
            "password_confirm": "Password123!",
            "agree_terms": "1",
        },
    )
    assert resp.status_code == 200
    assert "sudah terdaftar" in resp.get_data(as_text=True)


def test_admin_cannot_self_register(client):
    token = get_csrf_for_client(client)
    resp = client.post(
        "/daftar",
        data={
            "_csrf_token": token,
            "role": "admin",
            "email": "hacker@test.id",
            "password": "Password123!",
        },
    )
    assert resp.status_code == 200
    assert "tidak dapat mendaftar secara mandiri" in resp.get_data(as_text=True)


def test_partner_application_blocked_until_admin_approves(client, app, base_users):
    token = get_csrf_for_client(client)
    resp = client.post(
        "/daftar?role=pengepul",
        data={
            "_csrf_token": token,
            "role": "pengepul",
            "business_name": "PT Daur Jaya",
            "pic_name": "Rudi",
            "email": "rudi@daurjaya.id",
            "phone": "08123456789",
            "address": "Depok",
            "password": "Password123!",
            "agree_terms": "1",
            "nib_document": (make_valid_pdf_bytes(), "nib_resmi.pdf"),
        },
        content_type="multipart/form-data",
    )
    assert resp.status_code == 302
    assert "/status-kemitraan" in resp.headers["Location"]

    # Sebelum disetujui Admin, akses dashboard Pengepul diblok / dialihkan ke status kemitraan
    blocked = client.get("/pengepul/permintaan")
    assert blocked.status_code == 302
    assert "/status-kemitraan" in blocked.headers["Location"]

    # Admin menyetujui pengajuan mitra
    partner_csrf = get_csrf_for_client(client)
    client.post("/keluar", data={"_csrf_token": partner_csrf})
    login_as(client, "admin@test.id", "Password123!", "admin")
    admin_token = get_csrf_for_client(client)
    with app.app_context():
        app_id = PartnerApplication.query.filter_by(email="rudi@daurjaya.id").first().id

    decide = client.post(
        f"/admin/mitra/{app_id}/keputusan",
        data={"_csrf_token": admin_token, "decision": "approve"},
    )
    assert decide.status_code == 302

    # Keputusan tidak boleh diubah ulang (status terminal, FR-20)
    retry = client.post(
        f"/admin/mitra/{app_id}/keputusan",
        data={"_csrf_token": admin_token, "decision": "reject"},
        follow_redirects=True,
    )
    assert "sudah diputuskan sebelumnya" in retry.get_data(as_text=True)

    # Setelah disetujui, Pengepul bisa masuk dan buka portal
    client.post("/keluar", data={"_csrf_token": admin_token})
    login_resp = login_as(client, "rudi@daurjaya.id", "Password123!", "pengepul")
    assert login_resp.status_code == 302
    assert "/pengepul/permintaan" in login_resp.headers["Location"]


def test_reset_password_valid_reused_and_expired(client, app, base_users):
    with app.app_context():
        user = db.session.get(User, base_users["penyetor_id"])
        valid_token = PasswordResetToken(
            user_id=user.id,
            token="token-valid-123",
            expires_at=utc_now() + timedelta(minutes=15),
        )
        expired_token = PasswordResetToken(
            user_id=user.id,
            token="token-expired-123",
            expires_at=utc_now() - timedelta(minutes=1),
        )
        db.session.add_all([valid_token, expired_token])
        db.session.commit()

    # Token kadaluwarsa ditolak
    resp_exp = client.get("/reset-kata-sandi/token-expired-123")
    assert "kedaluwarsa" in resp_exp.get_data(as_text=True)

    # Token valid sukses reset sandi
    csrf = get_csrf_for_client(client)
    resp_ok = client.post(
        "/reset-kata-sandi/token-valid-123",
        data={"_csrf_token": csrf, "password": "NewPassword!99", "password_confirm": "NewPassword!99"},
    )
    assert resp_ok.status_code == 302

    # Token yang sudah dipakai tidak bisa dipakai ulang (BR-13)
    resp_reuse = client.get("/reset-kata-sandi/token-valid-123")
    assert "sudah digunakan" in resp_reuse.get_data(as_text=True)

    # Login dengan kata sandi baru berhasil
    login_ok = login_as(client, "sari@test.id", "NewPassword!99", "penyetor")
    assert login_ok.status_code == 302
    assert "/penyetor/dashboard" in login_ok.headers["Location"]
