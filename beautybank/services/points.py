"""Layanan perhitungan poin, tarif material, saldo, dan level lifetime (FR-08, BR-03 s.d. BR-09)."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import func

from beautybank.constants import DEFAULT_POINT_RATES, LEVEL_THRESHOLDS, SUPPORTED_MATERIALS
from beautybank.extensions import db
from beautybank.models import PointLedger, PointRate


def ensure_default_point_rates() -> None:
    """Pastikan tarif poin awal (BR-04) selalu tersedia di tabel point_rates."""
    existing = {row.material for row in PointRate.query.all()}
    created = False
    for material in SUPPORTED_MATERIALS:
        if material not in existing:
            db.session.add(PointRate(material=material, points_per_kg=DEFAULT_POINT_RATES[material]))
            created = True
    if created:
        db.session.commit()


def get_all_point_rates() -> dict[str, int]:
    """Kembalikan peta material -> tarif poin per kg saat ini."""
    ensure_default_point_rates()
    rates = {row.material: row.points_per_kg for row in PointRate.query.all()}
    return {m: rates.get(m, DEFAULT_POINT_RATES[m]) for m in SUPPORTED_MATERIALS}


def get_rate_for_material(material: str) -> int:
    """Ambil tarif poin/kg saat ini untuk satu material."""
    ensure_default_point_rates()
    row = PointRate.query.filter_by(material=material).first()
    if row is None:
        raise ValueError(f"Material '{material}' tidak didukung.")
    return row.points_per_kg


def calculate_points(actual_weight_kg: Decimal | str | float, rate_per_kg: int) -> int:
    """Hitung poin memakai Decimal dan pembulatan ke bilangan bulat terdekat (BR-03, BR-05)."""
    weight = Decimal(str(actual_weight_kg))
    if weight <= Decimal("0"):
        raise ValueError("Berat aktual harus lebih dari 0 kg.")
    raw_points = weight * Decimal(int(rate_per_kg))
    return int(raw_points.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def get_user_balance(user_id: int) -> int:
    """Hitung saldo poin aktif pengguna langsung dari PointLedger (kredit - debit)."""
    credit_sum, debit_sum = (
        db.session.query(
            func.coalesce(func.sum(PointLedger.credit), 0),
            func.coalesce(func.sum(PointLedger.debit), 0),
        )
        .filter(PointLedger.user_id == user_id)
        .one()
    )
    return int(credit_sum) - int(debit_sum)


def get_user_lifetime_points(user_id: int) -> int:
    """Hitung total poin lifetime yang pernah diperoleh pengguna (BR-07, BR-08)."""
    credit_sum = (
        db.session.query(func.coalesce(func.sum(PointLedger.credit), 0))
        .filter(PointLedger.user_id == user_id)
        .scalar()
    )
    return int(credit_sum or 0)


def compute_level_info(lifetime_points: int) -> dict:
    """Tentukan level, badge, dan progress menuju level berikutnya dari poin lifetime."""
    pts = max(0, int(lifetime_points))
    current = LEVEL_THRESHOLDS[0]
    next_level = None

    for idx, tier in enumerate(LEVEL_THRESHOLDS):
        max_pts = tier["max_points"]
        if max_pts is None or pts <= max_pts:
            current = tier
            if idx + 1 < len(LEVEL_THRESHOLDS):
                next_level = LEVEL_THRESHOLDS[idx + 1]
            break

    if next_level is None:
        return {
            "level": current["level"],
            "name": current["name"],
            "badge": current["badge"],
            "next_level_name": None,
            "points_to_next": 0,
            "progress_percent": 100,
        }

    span = next_level["min_points"] - current["min_points"]
    gained = pts - current["min_points"]
    progress = int(min(100, max(0, (gained / span) * 100))) if span > 0 else 100
    return {
        "level": current["level"],
        "name": current["name"],
        "badge": current["badge"],
        "next_level_name": next_level["name"],
        "points_to_next": max(0, next_level["min_points"] - pts),
        "progress_percent": progress,
    }


def get_user_point_summary(user_id: int) -> dict:
    """Ringkasan lengkap saldo, lifetime poin, dan level pengguna."""
    balance = get_user_balance(user_id)
    lifetime = get_user_lifetime_points(user_id)
    level_info = compute_level_info(lifetime)
    return {
        "balance": balance,
        "lifetime_points": lifetime,
        **level_info,
    }
