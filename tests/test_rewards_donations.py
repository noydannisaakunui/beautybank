"""Pengujian FR-09, FR-10, FR-19: Penukaran hadiah atomik, stok, penggunaan voucher 1x, donasi (PRD 16.4)."""

from __future__ import annotations

from decimal import Decimal

import pytest

from beautybank.extensions import db
from beautybank.models import DonationProgram, Location, Reward, User
from beautybank.services.points import get_user_point_summary
from beautybank.services.transactions import (
    BusinessRuleError,
    create_verified_dropbox_deposit,
    donate_points,
    mark_voucher_used,
    redeem_reward,
)


def test_redemption_atomic_stock_balance_and_single_use_voucher(app, base_users):
    with app.app_context():
        penyetor = db.session.get(User, base_users["penyetor_id"])
        collector = db.session.get(User, base_users["pengepul_id"])
        brand_user = db.session.get(User, base_users["brand_user_id"])
        loc = db.session.get(Location, base_users["location_id"])

        # Beri 600 poin (Level 2)
        create_verified_dropbox_deposit(penyetor, collector, loc, "Aluminium", Decimal("30.00"))

        reward_one_stock = Reward(
            brand_id=base_users["brand_profile_id"],
            name="Voucher Eksklusif",
            reward_type="Voucher",
            point_cost=400,
            stock=1,
            active=True,
        )
        reward_inactive = Reward(
            brand_id=base_users["brand_profile_id"],
            name="Voucher Nonaktif",
            reward_type="Voucher",
            point_cost=50,
            stock=10,
            active=False,
        )
        db.session.add_all([reward_one_stock, reward_inactive])
        db.session.commit()

        # Voucher nonaktif tidak bisa ditukar
        with pytest.raises(BusinessRuleError, match="tidak aktif"):
            redeem_reward(penyetor, reward_inactive.id)

        # Penukaran valid -> saldo berkurang jadi 200, stok jadi 0, level tetap Level 2 (BR-08)
        redemption = redeem_reward(penyetor, reward_one_stock.id)
        db.session.refresh(reward_one_stock)
        assert reward_one_stock.stock == 0

        summary = get_user_point_summary(penyetor.id)
        assert summary["balance"] == 200
        assert summary["lifetime_points"] == 600
        assert summary["level"] == 2

        # Penukaran ulang saat stok habis ditolak tanpa ubah saldo
        with pytest.raises(BusinessRuleError, match="habis"):
            redeem_reward(penyetor, reward_one_stock.id)
        assert get_user_point_summary(penyetor.id)["balance"] == 200

        # Brand tandai voucher digunakan 1x berhasil, aksi ke-2 ditolak (FR-19)
        used = mark_voucher_used(redemption.id, brand_user)
        assert used.status == "Digunakan"
        with pytest.raises(BusinessRuleError, match="sudah pernah ditandai digunakan"):
            mark_voucher_used(redemption.id, brand_user)


def test_donation_rules_insufficient_balance_and_inactive_program(app, base_users):
    with app.app_context():
        penyetor = db.session.get(User, base_users["penyetor_id"])
        collector = db.session.get(User, base_users["pengepul_id"])
        loc = db.session.get(Location, base_users["location_id"])

        create_verified_dropbox_deposit(penyetor, collector, loc, "PET", Decimal("10.00"))  # 100 poin

        active_prog = DonationProgram(name="Yayasan Hijau", beneficiary="Yayasan Hijau", min_points=50, active=True)
        inactive_prog = DonationProgram(name="Program Tutup", beneficiary="Yayasan X", min_points=50, active=False)
        db.session.add_all([active_prog, inactive_prog])
        db.session.commit()

        # Program nonaktif ditolak
        with pytest.raises(BusinessRuleError, match="tidak aktif"):
            donate_points(penyetor, inactive_prog.id, 50)

        # Melebihi saldo ditolak
        with pytest.raises(BusinessRuleError, match="tidak mencukupi"):
            donate_points(penyetor, active_prog.id, 500)

        # Donasi valid mengurangi saldo
        donation = donate_points(penyetor, active_prog.id, 60)
        assert donation.points == 60
        assert get_user_point_summary(penyetor.id)["balance"] == 40
