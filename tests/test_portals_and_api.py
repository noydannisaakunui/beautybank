"""Pengujian portal Pengepul/Brand/Admin, artikel Draft, lokasi tanpa koordinat, & REST API v1 (PRD 16.2 & 16.5)."""

from __future__ import annotations

from decimal import Decimal

import pytest

from beautybank.constants import ARTICLE_STATUS_DRAFT, ARTICLE_STATUS_PUBLISHED, LOCATION_STATUS_INACTIVE
from beautybank.extensions import db
from beautybank.models import Article, Location, ReadyStock, User
from beautybank.services.transactions import (
    BusinessRuleError,
    advance_batch_stage,
    create_processing_batch,
)
from tests.conftest import get_csrf_for_client, login_as


def test_batch_strict_sequence_and_ready_stock_creation(app, base_users):
    with app.app_context():
        collector = db.session.get(User, base_users["pengepul_id"])
        batch = create_processing_batch(collector, "PET", Decimal("15.00"))
        assert batch.stage == "Diterima"

        # Lewati tahap ditolak (BR-18)
        with pytest.raises(BusinessRuleError, match="tidak dapat dilewati"):
            advance_batch_stage(batch, collector, target_stage="Siap jual")

        # Jalankan 4 langkah berurutan -> mencapai Siap jual -> otomatis masuk ReadyStock
        for expected in ("Pencucian", "Pencacahan", "Pelletizing", "Siap jual"):
            advance_batch_stage(batch, collector)
            assert batch.stage == expected

        stock = ReadyStock.query.filter_by(batch_id=batch.id).first()
        assert stock is not None
        assert Decimal(str(stock.weight)) == Decimal("15.00")


def test_draft_article_hidden_from_public_and_inactive_location_hidden(client, app, base_users):
    with app.app_context():
        draft = Article(title="Draft Rahasia", topic="Poin", content="Isi draft", status=ARTICLE_STATUS_DRAFT)
        pub = Article(title="Artikel Publik", topic="Poin", content="Isi publik", status=ARTICLE_STATUS_PUBLISHED)
        inactive_loc = Location(name="Drop-box Tutup", address="Gudang lama", status=LOCATION_STATUS_INACTIVE)
        no_coord_loc = Location(name="Titik Tanpa Koordinat", address="Lobi Barat", lat=None, lng=None, status="Aktif")
        db.session.add_all([draft, pub, inactive_loc, no_coord_loc])
        db.session.commit()
        draft_id = draft.id

    # Artikel Draft 404 di web publik & API (BR-16)
    assert client.get(f"/edukasi/{draft_id}").status_code == 404
    assert client.get(f"/api/v1/articles/{draft_id}").status_code == 404

    # Lokasi nonaktif tidak tampil di halaman/API lokasi publik; lokasi tanpa koordinat tetap tampil (FR-05)
    loc_resp = client.get("/api/v1/locations")
    names = [item["nama"] for item in loc_resp.get_json()["data"]]
    assert "Drop-box Tutup" not in names
    assert "Titik Tanpa Koordinat" in names


def test_faq_chatbot_api_and_privacy_guard(client):
    csrf = get_csrf_for_client(client)

    # Pertanyaan kosong ditolak
    empty_resp = client.post("/api/v1/faq/chat", json={"question": "   "}, headers={"X-CSRF-Token": csrf})
    assert empty_resp.status_code == 400

    # Pertanyaan umum dijawab + menyertakan disclaimer
    ok_resp = client.post("/api/v1/faq/chat", json={"question": "Cara setor kemasan"}, headers={"X-CSRF-Token": csrf})
    assert ok_resp.status_code == 200
    body = ok_resp.get_json()["data"]
    assert "drop-box" in body["answer"].lower()
    assert "Indeks Produk" in body["disclaimer"]

    # Pertanyaan data pribadi ditolak dengan sopan (FR-15)
    priv_resp = client.post("/api/v1/faq/chat", json={"question": "Berapa saldo saya?"}, headers={"X-CSRF-Token": csrf})
    assert "tidak memiliki akses ke data pribadi" in priv_resp.get_json()["data"]["answer"].lower()


def test_rbac_blocks_cross_role_access_and_admin_csv_export(client, base_users):
    # Penyetor tidak bisa akses portal Admin, Pengepul, atau Brand
    login_as(client, "sari@test.id", "Password123!", "penyetor")
    assert client.get("/admin/dashboard").status_code == 403
    assert client.get("/pengepul/permintaan").status_code == 403
    assert client.get("/brand/dashboard").status_code == 403
    assert client.get("/api/v1/admin/dashboard").status_code == 403

    # Admin dapat mengunduh laporan CSV
    csrf = get_csrf_for_client(client)
    client.post("/keluar", data={"_csrf_token": csrf})
    login_as(client, "admin@test.id", "Password123!", "admin")
    csv_resp = client.get("/admin/laporan/unduh?periode=month")
    assert csv_resp.status_code == 200
    assert "text/csv" in csv_resp.content_type
    assert "Material,Berat Terkumpul (kg),Poin Keluar" in csv_resp.get_data(as_text=True)
