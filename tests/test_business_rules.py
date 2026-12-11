"""Pengujian aturan bisnis inti: jemput min 2 kg, berat aktual, rate snapshot, anti double-credit, level lifetime (PRD 16.3)."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

import pytest

from beautybank.extensions import db
from beautybank.models import Location, PointRate, User, utc_now
from beautybank.services.points import get_user_point_summary
from beautybank.services.transactions import (
    BusinessRuleError,
    complete_pickup_request,
    create_pickup_request,
    create_verified_dropbox_deposit,
    respond_pickup_request,
    verify_pending_deposit,
)


def test_pickup_validation_min_weight_and_past_date(app, base_users):
    with app.app_context():
        user = db.session.get(User, base_users["penyetor_id"])

        # Di bawah 2 kg ditolak (BR-02)
        with pytest.raises(BusinessRuleError, match="2 kg"):
            create_pickup_request(
                user=user,
                material="PET",
                estimated_weight=Decimal("1.50"),
                address="Depok",
                requested_at=utc_now() + timedelta(days=1),
            )

        # Tanggal masa lalu ditolak (FR-07)
        with pytest.raises(BusinessRuleError, match="masa lalu"):
            create_pickup_request(
                user=user,
                material="PET",
                estimated_weight=Decimal("2.50"),
                address="Depok",
                requested_at=utc_now() - timedelta(hours=2),
            )


def test_pickup_actual_weight_points_and_rate_snapshot(app, base_users):
    with app.app_context():
        user = db.session.get(User, base_users["penyetor_id"])
        collector = db.session.get(User, base_users["pengepul_id"])

        # Ajukan 3.0 kg PET, tetapi saat ditimbang aktual 2.45 kg PET (tarif awal 10 -> 24.5 -> dibulatkan 25 poin)
        pickup = create_pickup_request(
            user=user,
            material="PET",
            estimated_weight=Decimal("3.00"),
            address="Depok",
            requested_at=utc_now() + timedelta(days=1),
        )
        respond_pickup_request(pickup, collector, action="accept")
        deposit = complete_pickup_request(
            pickup=pickup,
            collector=collector,
            actual_material="PET",
            actual_weight=Decimal("2.45"),
            item_count=12,
        )

        assert deposit.rate_snapshot == 10
        assert deposit.points_awarded == 25  # ROUND_HALF_UP dari 24.5

        # Admin mengubah tarif PET menjadi 50 -> transaksi lama tetap 25 poin (rate_snapshot = 10, BR-06)
        pet_rate = PointRate.query.filter_by(material="PET").first()
        pet_rate.points_per_kg = 50
        db.session.commit()

        db.session.refresh(deposit)
        assert deposit.rate_snapshot == 10
        assert deposit.points_awarded == 25

        # Tidak boleh dikreditkan dua kali (BR-09)
        with pytest.raises(BusinessRuleError, match="sudah terverifikasi"):
            verify_pending_deposit(deposit, collector)


def test_unverified_deposit_grants_zero_points_and_level_uses_lifetime(app, base_users):
    with app.app_context():
        user = db.session.get(User, base_users["penyetor_id"])
        collector = db.session.get(User, base_users["pengepul_id"])
        loc = db.session.get(Location, base_users["location_id"])

        # Setoran belum terverifikasi -> saldo tetap 0
        pending = create_verified_dropbox_deposit(
            depositor=user,
            actor=collector,
            location=loc,
            material="Aluminium",
            actual_weight=Decimal("30.00"),
            verify_now=False,
        )
        assert pending.points_credited is False
        assert get_user_point_summary(user.id)["balance"] == 0

        # Setelah diverifikasi: 30 kg * 20 poin/kg = 600 poin -> naik ke Level 2 (500-1499)
        verify_pending_deposit(pending, collector)
        summary = get_user_point_summary(user.id)
        assert summary["balance"] == 600
        assert summary["lifetime_points"] == 600
        assert summary["level"] == 2


def test_rejected_pickup_cannot_be_completed(app, base_users):
    with app.app_context():
        user = db.session.get(User, base_users["penyetor_id"])
        collector = db.session.get(User, base_users["pengepul_id"])

        pickup = create_pickup_request(
            user=user,
            material="HDPE",
            estimated_weight=Decimal("2.00"),
            address="Depok",
            requested_at=utc_now() + timedelta(days=1),
        )
        respond_pickup_request(pickup, collector, action="reject")

        with pytest.raises(BusinessRuleError, match="Dijadwalkan"):
            complete_pickup_request(pickup, collector, "HDPE", Decimal("2.00"))
        assert get_user_point_summary(user.id)["balance"] == 0
