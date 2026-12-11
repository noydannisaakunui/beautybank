"""Transaksi bisnis atomik Beauty Bank (setoran, jemput, penukaran, donasi, batch, dampak).

Semua operasi finansial poin dan stok dijalankan dalam satu transaksi database
untuk menjamin konsistensi saldo, stok, dan status (PRD 10.3 & 12.1).
"""

from __future__ import annotations

import secrets
from datetime import date, datetime, timedelta
from decimal import Decimal

from sqlalchemy import func, update

from beautybank.constants import (
    BATCH_STAGES,
    DEPOSIT_STATUS_COMPLETED,
    DEPOSIT_STATUS_RECEIVED,
    DEPOSIT_STATUS_REJECTED,
    DEPOSIT_STATUS_SUBMITTED,
    DEPOSIT_STATUS_WEIGHING,
    LOCATION_STATUS_ACTIVE,
    MIN_PICKUP_WEIGHT_KG,
    PICKUP_STATUS_COMPLETED,
    PICKUP_STATUS_REJECTED,
    PICKUP_STATUS_SCHEDULED,
    PICKUP_STATUS_WAITING,
    ROLE_PENYETOR,
    SUPPORTED_MATERIALS,
    VOUCHER_STATUS_EXPIRED,
    VOUCHER_STATUS_UNUSED,
    VOUCHER_STATUS_USED,
)
from beautybank.extensions import db
from beautybank.models import (
    Deposit,
    DepositStatusHistory,
    Donation,
    DonationProgram,
    Location,
    PickupRequest,
    PointLedger,
    ProcessingBatch,
    ReadyStock,
    Redemption,
    Reward,
    User,
    VoucherUsage,
    utc_now,
)
from beautybank.services.points import (
    calculate_points,
    get_rate_for_material,
    get_user_balance,
)


class BusinessRuleError(ValueError):
    """Error pelanggaran aturan bisnis yang aman ditampilkan ke pengguna."""


def _generate_code(prefix: str) -> str:
    """Buat kode transaksi unik yang ringkas dan mudah dibaca."""
    suffix = secrets.token_hex(3).upper()
    return f"{prefix}-{suffix}"


# ---------------------------------------------------------------------------
# 1. Permintaan Jemput & Setoran Terverifikasi
# ---------------------------------------------------------------------------


def create_pickup_request(
    user: User,
    material: str,
    estimated_weight: Decimal,
    address: str,
    requested_at: datetime,
    note: str = "",
    image_path: str | None = None,
) -> PickupRequest:
    """Buat permintaan penjemputan baru oleh Penyetor (FR-07, BR-02)."""
    if material not in SUPPORTED_MATERIALS:
        raise BusinessRuleError("Pilih material kemasan yang didukung (PET, HDPE, PP, Kaca, atau Aluminium).")
    if estimated_weight < MIN_PICKUP_WEIGHT_KG:
        raise BusinessRuleError("Perkiraan berat minimum untuk penjemputan adalah 2 kg.")
    if not address.strip():
        raise BusinessRuleError("Alamat penjemputan wajib diisi.")
    if requested_at < utc_now() - timedelta(minutes=1):
        raise BusinessRuleError("Tanggal dan waktu penjemputan tidak boleh di masa lalu.")

    pickup = PickupRequest(
        request_code=_generate_code("JMP"),
        user_id=user.id,
        material=material,
        estimated_weight=estimated_weight,
        address=address.strip(),
        requested_at=requested_at,
        note=(note or "").strip(),
        image_path=image_path,
        status=PICKUP_STATUS_WAITING,
    )
    db.session.add(pickup)
    db.session.flush()

    db.session.add(
        DepositStatusHistory(
            pickup_request_id=pickup.id,
            status=DEPOSIT_STATUS_SUBMITTED,
            actor_id=user.id,
            note=f"Permintaan jemput diajukan ({material}, est. {estimated_weight} kg).",
        )
    )
    db.session.commit()
    return pickup


def respond_pickup_request(pickup: PickupRequest, collector: User, action: str, note: str = "") -> PickupRequest:
    """Pengepul menerima (Menunggu -> Dijadwalkan) atau menolak (Menunggu -> Ditolak)."""
    if pickup.status != PICKUP_STATUS_WAITING:
        raise BusinessRuleError("Permintaan ini sudah diproses sebelumnya.")
    if pickup.collector_id is not None and pickup.collector_id != collector.id:
        raise BusinessRuleError("Permintaan ini ditugaskan ke pengepul lain.")

    if action == "accept":
        pickup.status = PICKUP_STATUS_SCHEDULED
        pickup.collector_id = collector.id
        db.session.add(
            DepositStatusHistory(
                pickup_request_id=pickup.id,
                status=DEPOSIT_STATUS_RECEIVED,
                actor_id=collector.id,
                note=note or "Permintaan diterima dan dijadwalkan oleh pengepul.",
            )
        )
    elif action == "reject":
        pickup.status = PICKUP_STATUS_REJECTED
        pickup.collector_id = collector.id
        db.session.add(
            DepositStatusHistory(
                pickup_request_id=pickup.id,
                status=DEPOSIT_STATUS_REJECTED,
                actor_id=collector.id,
                note=note or "Permintaan ditolak oleh pengepul.",
            )
        )
    else:
        raise BusinessRuleError("Aksi tidak dikenal.")

    db.session.commit()
    return pickup


def complete_pickup_request(
    pickup: PickupRequest,
    collector: User,
    actual_material: str,
    actual_weight: Decimal,
    item_count: int = 1,
    note: str = "",
) -> Deposit:
    """Selesaikan penjemputan, catat berat aktual, verifikasi setoran, dan kreditkan poin 1x (BR-03, BR-09)."""
    if pickup.status != PICKUP_STATUS_SCHEDULED:
        raise BusinessRuleError("Hanya permintaan berstatus Dijadwalkan yang dapat diselesaikan.")
    if pickup.collector_id != collector.id:
        raise BusinessRuleError("Anda hanya dapat menyelesaikan permintaan yang Anda tangani.")
    if pickup.deposit is not None:
        raise BusinessRuleError("Setoran untuk permintaan ini sudah pernah diverifikasi.")
    if actual_material not in SUPPORTED_MATERIALS:
        raise BusinessRuleError("Material aktual tidak valid.")
    if actual_weight <= Decimal("0"):
        raise BusinessRuleError("Berat aktual harus lebih dari 0 kg.")

    rate_snapshot = get_rate_for_material(actual_material)
    points = calculate_points(actual_weight, rate_snapshot)

    pickup.status = PICKUP_STATUS_COMPLETED
    pickup.actual_material = actual_material
    pickup.actual_weight = actual_weight

    now = utc_now()
    deposit = Deposit(
        deposit_code=_generate_code("S"),
        user_id=pickup.user_id,
        collector_id=collector.id,
        pickup_request_id=pickup.id,
        source="jemput",
        product_note=f"Jemput #{pickup.request_code}",
        material=actual_material,
        actual_weight=actual_weight,
        item_count=max(1, int(item_count)),
        verified_status=DEPOSIT_STATUS_COMPLETED,
        points_awarded=points,
        rate_snapshot=rate_snapshot,
        points_credited=True,
        verified_at=now,
    )
    db.session.add(deposit)
    db.session.flush()

    db.session.add(
        DepositStatusHistory(
            deposit_id=deposit.id,
            pickup_request_id=pickup.id,
            status=DEPOSIT_STATUS_WEIGHING,
            actor_id=collector.id,
            note=f"Ditimbang: {actual_weight} kg ({actual_material}).",
        )
    )
    db.session.add(
        DepositStatusHistory(
            deposit_id=deposit.id,
            pickup_request_id=pickup.id,
            status=DEPOSIT_STATUS_COMPLETED,
            actor_id=collector.id,
            note=note or f"Setoran terverifikasi. +{points} poin (tarif {rate_snapshot} poin/kg).",
        )
    )

    new_balance = get_user_balance(pickup.user_id) + points
    db.session.add(
        PointLedger(
            user_id=pickup.user_id,
            transaction_type="deposit_credit",
            reference_id=deposit.deposit_code,
            description=f"Setoran jemput {actual_material} ({actual_weight} kg)",
            credit=points,
            debit=0,
            balance_snapshot=new_balance,
        )
    )
    db.session.commit()
    return deposit


def create_verified_dropbox_deposit(
    depositor: User,
    actor: User,
    location: Location | None,
    material: str,
    actual_weight: Decimal,
    product_note: str = "",
    item_count: int = 1,
    verify_now: bool = True,
) -> Deposit:
    """Catat setoran drop-box oleh petugas/Pengepul/Admin (FR-06, BR-03, BR-09)."""
    if depositor.role != ROLE_PENYETOR:
        raise BusinessRuleError("Target akun harus berrole Penyetor.")
    if material not in SUPPORTED_MATERIALS:
        raise BusinessRuleError("Material tidak didukung.")
    if actual_weight <= Decimal("0"):
        raise BusinessRuleError("Berat aktual harus lebih dari 0 kg.")
    if location is not None and location.status != LOCATION_STATUS_ACTIVE:
        raise BusinessRuleError("Lokasi drop-box tidak aktif.")

    rate_snapshot = get_rate_for_material(material)
    points = calculate_points(actual_weight, rate_snapshot) if verify_now else 0
    now = utc_now()

    deposit = Deposit(
        deposit_code=_generate_code("S"),
        user_id=depositor.id,
        collector_id=actor.id,
        location_id=location.id if location else None,
        source="drop_box",
        product_note=(product_note or "Setoran kemasan drop-box").strip(),
        material=material,
        actual_weight=actual_weight,
        item_count=max(1, int(item_count)),
        verified_status=DEPOSIT_STATUS_COMPLETED if verify_now else DEPOSIT_STATUS_WEIGHING,
        points_awarded=points,
        rate_snapshot=rate_snapshot,
        points_credited=bool(verify_now),
        verified_at=now if verify_now else None,
    )
    db.session.add(deposit)
    db.session.flush()

    db.session.add(
        DepositStatusHistory(
            deposit_id=deposit.id,
            status=DEPOSIT_STATUS_RECEIVED,
            actor_id=actor.id,
            note=f"Kemasan diterima di {location.name if location else 'titik setor'}.",
        )
    )

    if verify_now:
        db.session.add(
            DepositStatusHistory(
                deposit_id=deposit.id,
                status=DEPOSIT_STATUS_COMPLETED,
                actor_id=actor.id,
                note=f"Terverifikasi: {actual_weight} kg {material}. +{points} poin.",
            )
        )
        new_balance = get_user_balance(depositor.id) + points
        db.session.add(
            PointLedger(
                user_id=depositor.id,
                transaction_type="deposit_credit",
                reference_id=deposit.deposit_code,
                description=f"Setoran drop-box {material} ({actual_weight} kg)",
                credit=points,
                debit=0,
                balance_snapshot=new_balance,
            )
        )
    else:
        db.session.add(
            DepositStatusHistory(
                deposit_id=deposit.id,
                status=DEPOSIT_STATUS_WEIGHING,
                actor_id=actor.id,
                note="Menunggu verifikasi berat akhir.",
            )
        )

    db.session.commit()
    return deposit


def verify_pending_deposit(deposit: Deposit, actor: User) -> Deposit:
    """Verifikasi setoran tertunda dan pastikan poin hanya dikreditkan sekali (BR-09)."""
    if deposit.points_credited or deposit.verified_status == DEPOSIT_STATUS_COMPLETED:
        raise BusinessRuleError("Setoran ini sudah terverifikasi sebelumnya.")
    if deposit.verified_status == DEPOSIT_STATUS_REJECTED:
        raise BusinessRuleError("Setoran yang ditolak tidak dapat diverifikasi.")

    rate_snapshot = deposit.rate_snapshot or get_rate_for_material(deposit.material)
    points = calculate_points(deposit.actual_weight, rate_snapshot)

    deposit.rate_snapshot = rate_snapshot
    deposit.points_awarded = points
    deposit.verified_status = DEPOSIT_STATUS_COMPLETED
    deposit.points_credited = True
    deposit.verified_at = utc_now()

    db.session.add(
        DepositStatusHistory(
            deposit_id=deposit.id,
            status=DEPOSIT_STATUS_COMPLETED,
            actor_id=actor.id,
            note=f"Setoran diverifikasi. +{points} poin.",
        )
    )
    new_balance = get_user_balance(deposit.user_id) + points
    db.session.add(
        PointLedger(
            user_id=deposit.user_id,
            transaction_type="deposit_credit",
            reference_id=deposit.deposit_code,
            description=f"Verifikasi setoran {deposit.material} ({deposit.actual_weight} kg)",
            credit=points,
            debit=0,
            balance_snapshot=new_balance,
        )
    )
    db.session.commit()
    return deposit


# ---------------------------------------------------------------------------
# 2. Penukaran Hadiah, Penggunaan Voucher, dan Donasi (FR-09, FR-10, FR-19)
# ---------------------------------------------------------------------------


def redeem_reward(user: User, reward_id: int) -> Redemption:
    """Tukarkan poin dengan hadiah secara atomik (BR-08, BR-19, PRD 10.3)."""
    reward = db.session.get(Reward, reward_id)
    if reward is None:
        raise BusinessRuleError("Hadiah tidak ditemukan.")
    if not reward.active:
        raise BusinessRuleError("Hadiah ini sedang tidak aktif.")
    if reward.expiry_date and reward.expiry_date < date.today():
        raise BusinessRuleError("Masa berlaku hadiah ini sudah habis.")
    if reward.stock <= 0:
        raise BusinessRuleError("Stok hadiah ini sudah habis.")

    current_balance = get_user_balance(user.id)
    if current_balance < reward.point_cost:
        raise BusinessRuleError(
            f"Saldo poin Anda ({current_balance}) belum cukup. Dibutuhkan {reward.point_cost} poin."
        )

    # Atomic conditional update agar dua transaksi bersamaan tidak membuat stok negatif
    result = db.session.execute(
        update(Reward)
        .where(Reward.id == reward.id, Reward.active.is_(True), Reward.stock > 0)
        .values(stock=Reward.stock - 1)
    )
    if result.rowcount != 1:
        db.session.rollback()
        raise BusinessRuleError("Stok hadiah baru saja habis atau tidak aktif.")

    voucher_code = f"BB-{secrets.token_hex(4).upper()}"
    redemption = Redemption(
        user_id=user.id,
        reward_id=reward.id,
        point_cost=reward.point_cost,
        voucher_code=voucher_code,
        status=VOUCHER_STATUS_UNUSED,
        expiry_date=reward.expiry_date or (date.today() + timedelta(days=90)),
    )
    db.session.add(redemption)
    db.session.flush()

    new_balance = current_balance - reward.point_cost
    db.session.add(
        PointLedger(
            user_id=user.id,
            transaction_type="redemption_debit",
            reference_id=voucher_code,
            description=f"Tukar hadiah: {reward.name}",
            credit=0,
            debit=reward.point_cost,
            balance_snapshot=new_balance,
        )
    )
    db.session.commit()
    return redemption


def mark_voucher_used(redemption_id: int, brand_user: User) -> Redemption:
    """Brand menandai voucher miliknya telah digunakan (hanya boleh 1x, FR-19)."""
    if brand_user.brand_profile is None:
        raise BusinessRuleError("Profil brand belum tersedia.")

    redemption = db.session.get(Redemption, redemption_id)
    if redemption is None or redemption.reward.brand_id != brand_user.brand_profile.id:
        raise BusinessRuleError("Penukaran voucher tidak ditemukan untuk brand Anda.")

    if redemption.status == VOUCHER_STATUS_USED or redemption.usage is not None:
        raise BusinessRuleError("Voucher ini sudah pernah ditandai digunakan.")
    if redemption.expiry_date and redemption.expiry_date < date.today():
        redemption.status = VOUCHER_STATUS_EXPIRED
        db.session.commit()
        raise BusinessRuleError("Voucher ini sudah kedaluwarsa.")

    redemption.status = VOUCHER_STATUS_USED
    db.session.add(
        VoucherUsage(
            redemption_id=redemption.id,
            brand_id=brand_user.brand_profile.id,
            used_by=brand_user.id,
        )
    )
    db.session.commit()
    return redemption


def donate_points(user: User, program_id: int, points: int) -> Donation:
    """Donasikan poin ke program donasi aktif secara atomik (FR-10, BR-08)."""
    program = db.session.get(DonationProgram, program_id)
    if program is None:
        raise BusinessRuleError("Program donasi tidak ditemukan.")
    if not program.active:
        raise BusinessRuleError("Program donasi sedang tidak aktif.")
    if points <= 0:
        raise BusinessRuleError("Jumlah poin donasi harus lebih dari 0.")
    if points < program.min_points:
        raise BusinessRuleError(f"Minimum donasi untuk program ini adalah {program.min_points} poin.")

    current_balance = get_user_balance(user.id)
    if current_balance < points:
        raise BusinessRuleError(f"Saldo poin Anda ({current_balance}) tidak mencukupi.")

    donation = Donation(user_id=user.id, program_id=program.id, points=points)
    db.session.add(donation)
    db.session.flush()

    new_balance = current_balance - points
    db.session.add(
        PointLedger(
            user_id=user.id,
            transaction_type="donation_debit",
            reference_id=f"DON-{donation.id}",
            description=f"Donasi ke {program.name}",
            credit=0,
            debit=points,
            balance_snapshot=new_balance,
        )
    )
    db.session.commit()
    return donation


# ---------------------------------------------------------------------------
# 3. Pengolahan Batch & Stok Siap Jual Pengepul (FR-17, FR-18, BR-18)
# ---------------------------------------------------------------------------


def create_processing_batch(collector: User, material: str, weight: Decimal) -> ProcessingBatch:
    """Buat batch pengolahan baru pada tahap awal (Diterima)."""
    if material not in SUPPORTED_MATERIALS:
        raise BusinessRuleError("Material tidak didukung.")
    if weight <= Decimal("0"):
        raise BusinessRuleError("Berat batch harus lebih besar dari 0 kg.")

    count = ProcessingBatch.query.count() + 1
    code = f"B-{count:03d}"
    while ProcessingBatch.query.filter_by(batch_code=code).first() is not None:
        code = _generate_code("B")

    batch = ProcessingBatch(
        collector_id=collector.id,
        batch_code=code,
        material=material,
        weight=weight,
        stage=BATCH_STAGES[0],
    )
    db.session.add(batch)
    db.session.commit()
    return batch


def advance_batch_stage(batch: ProcessingBatch, collector: User, target_stage: str | None = None) -> ProcessingBatch:
    """Majukan batch tepat satu tahap sesuai urutan BR-18; otomatis tambah ReadyStock saat Siap jual."""
    if batch.collector_id != collector.id:
        raise BusinessRuleError("Anda hanya dapat mengelola batch milik Anda sendiri.")

    next_stage = batch.next_stage
    if next_stage is None:
        raise BusinessRuleError("Batch ini sudah berada di tahap akhir (Siap jual).")

    if target_stage and target_stage != next_stage:
        raise BusinessRuleError(
            f"Tahap tidak dapat dilewati atau dimundurkan. Tahap berikutnya yang sah adalah '{next_stage}'."
        )

    batch.stage = next_stage
    batch.updated_at = utc_now()

    if next_stage == BATCH_STAGES[-1] and batch.ready_stock is None:
        db.session.add(
            ReadyStock(
                collector_id=collector.id,
                material=batch.material,
                weight=batch.weight,
                batch_id=batch.id,
                status="Siap jual",
            )
        )

    db.session.commit()
    return batch


# ---------------------------------------------------------------------------
# 4. Statistik Dampak Publik & Laporan Admin (FR-13, FR-20, BR-20)
# ---------------------------------------------------------------------------


def get_period_cutoff(period: str) -> datetime | None:
    """Hitung batas tanggal awal untuk filter periode ('all', 'month', '3months', 'year')."""
    now = utc_now()
    if period == "month":
        return now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    if period == "3months":
        return now - timedelta(days=90)
    if period == "year":
        return now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
    return None


def compute_platform_impact(period: str = "all") -> dict:
    """Hitung metrik dampak & komposisi material hanya dari setoran terverifikasi (BR-20)."""
    cutoff = get_period_cutoff(period)

    query = Deposit.query.filter(Deposit.verified_status == DEPOSIT_STATUS_COMPLETED)
    if cutoff is not None:
        query = query.filter(Deposit.created_at >= cutoff)

    verified_deposits = query.all()

    total_weight = sum((Decimal(str(d.actual_weight)) for d in verified_deposits), Decimal("0"))
    total_items = sum((d.item_count for d in verified_deposits), 0)
    total_deposits = len(verified_deposits)
    total_points_issued = sum((d.points_awarded for d in verified_deposits), 0)

    active_depositors = (
        User.query.filter_by(role=ROLE_PENYETOR, status="active").count()
    )
    active_dropboxes = (
        Location.query.filter_by(status=LOCATION_STATUS_ACTIVE).count()
    )
    points_redeemed_sum = (
        db.session.query(func.coalesce(func.sum(PointLedger.debit), 0)).scalar() or 0
    )

    # Komposisi material per periode
    weight_by_material = {m: Decimal("0") for m in SUPPORTED_MATERIALS}
    points_by_material = {m: 0 for m in SUPPORTED_MATERIALS}
    for d in verified_deposits:
        if d.material in weight_by_material:
            weight_by_material[d.material] += Decimal(str(d.actual_weight))
            points_by_material[d.material] += int(d.points_awarded)

    composition = []
    for material in SUPPORTED_MATERIALS:
        w = weight_by_material[material]
        pct = int(round((float(w) / float(total_weight)) * 100)) if total_weight > 0 else 0
        composition.append(
            {
                "material": material,
                "weight": w,
                "points": points_by_material[material],
                "percent": pct,
            }
        )

    # Grafik berat setoran 6 bulan terakhir
    now = utc_now()
    monthly = []
    bulan_singkat = ["", "Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
    for offset in range(5, -1, -1):
        month_idx = now.month - offset
        year = now.year
        while month_idx <= 0:
            month_idx += 12
            year -= 1
        month_weight = sum(
            (
                Decimal(str(d.actual_weight))
                for d in verified_deposits
                if d.created_at.year == year and d.created_at.month == month_idx
            ),
            Decimal("0"),
        )
        monthly.append(
            {
                "label": f"{bulan_singkat[month_idx]} {str(year)[2:]}",
                "weight": float(month_weight),
            }
        )

    max_monthly = max((m["weight"] for m in monthly), default=0.0)
    for m in monthly:
        m["height_percent"] = int(round((m["weight"] / max_monthly) * 100)) if max_monthly > 0 else 8

    return {
        "total_items": total_items,
        "total_weight": total_weight,
        "total_deposits": total_deposits,
        "total_points_issued": total_points_issued,
        "active_depositors": active_depositors,
        "active_dropboxes": active_dropboxes,
        "points_redeemed": int(points_redeemed_sum),
        "composition": composition,
        "monthly": monthly,
    }
