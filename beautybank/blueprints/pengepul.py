"""Blueprint portal Pengepul: Permintaan, Pengolahan Batch, Stok, dan Akun (FR-16 s.d. FR-18)."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from beautybank.constants import (
    BATCH_STAGES,
    LOCATION_STATUS_ACTIVE,
    PICKUP_STATUS_COMPLETED,
    PICKUP_STATUS_REJECTED,
    PICKUP_STATUS_SCHEDULED,
    PICKUP_STATUS_WAITING,
    ROLE_PENGEPUL,
    ROLE_PENYETOR,
    SUPPORTED_MATERIALS,
)
from beautybank.extensions import db
from beautybank.models import (
    CollectorProfile,
    Deposit,
    Location,
    PickupRequest,
    ProcessingBatch,
    ReadyStock,
    User,
)
from beautybank.services.transactions import (
    BusinessRuleError,
    advance_batch_stage,
    complete_pickup_request,
    create_processing_batch,
    create_verified_dropbox_deposit,
    respond_pickup_request,
)
from beautybank.utils.auth import role_required

pengepul_bp = Blueprint("pengepul", __name__, url_prefix="/pengepul")


def _ensure_collector_profile(user: User) -> CollectorProfile:
    """Pastikan profil pengepul tersedia saat mengakses portal."""
    if user.collector_profile is not None:
        return user.collector_profile
    app_data = user.partner_application
    profile = CollectorProfile(
        user_id=user.id,
        business_name=app_data.business_name if app_data else user.name,
        pic_name=app_data.pic_name if app_data else user.name,
        phone=app_data.phone if app_data else (user.phone or ""),
        warehouse_address=app_data.address if app_data else (user.address or ""),
        operating_area=app_data.operating_area if app_data else "",
        accepted_materials_csv=app_data.materials_csv if app_data else ",".join(SUPPORTED_MATERIALS),
    )
    db.session.add(profile)
    db.session.commit()
    return profile


@pengepul_bp.route("/")
@pengepul_bp.route("/permintaan")
@role_required(ROLE_PENGEPUL)
def permintaan():
    """Dashboard & daftar permintaan jemput yang tersedia/ditangani Pengepul (FR-16)."""
    collector = g.current_user
    profile = _ensure_collector_profile(collector)

    # Permintaan yang belum diklaim (Menunggu) atau milik pengepul ini
    requests_list = (
        PickupRequest.query.filter(
            (PickupRequest.collector_id == collector.id)
            | (
                (PickupRequest.collector_id.is_(None))
                & (PickupRequest.status == PICKUP_STATUS_WAITING)
            )
        )
        .order_by(PickupRequest.created_at.desc())
        .all()
    )

    kpis = {
        "waiting": sum(1 for r in requests_list if r.status == PICKUP_STATUS_WAITING),
        "scheduled": sum(1 for r in requests_list if r.status == PICKUP_STATUS_SCHEDULED),
        "completed": sum(1 for r in requests_list if r.status == PICKUP_STATUS_COMPLETED),
        "rejected": sum(1 for r in requests_list if r.status == PICKUP_STATUS_REJECTED),
    }

    depositors = User.query.filter_by(role=ROLE_PENYETOR, status="active").order_by(User.name.asc()).all()
    locations = Location.query.filter_by(status=LOCATION_STATUS_ACTIVE).order_by(Location.name.asc()).all()

    return render_template(
        "pengepul/permintaan.html",
        profile=profile,
        requests_list=requests_list,
        kpis=kpis,
        materials=SUPPORTED_MATERIALS,
        depositors=depositors,
        locations=locations,
    )


@pengepul_bp.route("/permintaan/<int:pickup_id>/respon", methods=["POST"])
@role_required(ROLE_PENGEPUL)
def respond_pickup(pickup_id: int):
    """Terima atau tolak permintaan jemput berstatus Menunggu."""
    pickup = db.get_or_404(PickupRequest, pickup_id)
    action = request.form.get("action", "")
    note = (request.form.get("note") or "").strip()
    try:
        respond_pickup_request(pickup, g.current_user, action=action, note=note)
        msg = "Permintaan dijadwalkan." if action == "accept" else "Permintaan telah ditolak."
        flash(msg, "success")
    except BusinessRuleError as exc:
        flash(str(exc), "danger")
    return redirect(url_for("pengepul.permintaan"))


@pengepul_bp.route("/permintaan/<int:pickup_id>/selesai", methods=["POST"])
@role_required(ROLE_PENGEPUL)
def finish_pickup(pickup_id: int):
    """Selesaikan penjemputan dengan berat aktual & material aktual lalu kreditkan poin (BR-03)."""
    pickup = db.get_or_404(PickupRequest, pickup_id)
    actual_material = (request.form.get("actual_material") or pickup.material).strip()
    weight_raw = (request.form.get("actual_weight") or "").strip().replace(",", ".")
    item_count_raw = (request.form.get("item_count") or "1").strip()

    try:
        actual_weight = Decimal(weight_raw)
        item_count = max(1, int(item_count_raw))
    except (InvalidOperation, ValueError):
        flash("Masukkan berat aktual dan jumlah kemasan yang valid.", "danger")
        return redirect(url_for("pengepul.permintaan"))

    try:
        deposit = complete_pickup_request(
            pickup=pickup,
            collector=g.current_user,
            actual_material=actual_material,
            actual_weight=actual_weight,
            item_count=item_count,
        )
        flash(
            f"Penjemputan selesai! Setoran #{deposit.deposit_code} terverifikasi (+{deposit.points_awarded} poin).",
            "success",
        )
    except BusinessRuleError as exc:
        flash(str(exc), "danger")
    return redirect(url_for("pengepul.permintaan"))


@pengepul_bp.route("/setoran-dropbox", methods=["POST"])
@role_required(ROLE_PENGEPUL)
def record_dropbox_deposit():
    """Catat & verifikasi setoran drop-box secara resmi oleh petugas/Pengepul (FR-06)."""
    depositor_id = request.form.get("depositor_id", type=int)
    location_id = request.form.get("location_id", type=int)
    material = (request.form.get("material") or "").strip()
    weight_raw = (request.form.get("actual_weight") or "").strip().replace(",", ".")
    product_note = (request.form.get("product_note") or "").strip()
    item_count = request.form.get("item_count", default=1, type=int)

    depositor = db.session.get(User, depositor_id) if depositor_id else None
    location = db.session.get(Location, location_id) if location_id else None
    if depositor is None:
        flash("Pilih akun Penyetor yang valid.", "danger")
        return redirect(url_for("pengepul.permintaan"))

    try:
        actual_weight = Decimal(weight_raw)
    except (InvalidOperation, ValueError):
        flash("Berat aktual tidak valid.", "danger")
        return redirect(url_for("pengepul.permintaan"))

    try:
        deposit = create_verified_dropbox_deposit(
            depositor=depositor,
            actor=g.current_user,
            location=location,
            material=material,
            actual_weight=actual_weight,
            product_note=product_note,
            item_count=item_count,
            verify_now=True,
        )
        flash(
            f"Setoran drop-box #{deposit.deposit_code} dicatat & diverifikasi (+{deposit.points_awarded} poin untuk {depositor.name}).",
            "success",
        )
    except BusinessRuleError as exc:
        flash(str(exc), "danger")
    return redirect(url_for("pengepul.permintaan"))


@pengepul_bp.route("/pengolahan", methods=["GET", "POST"])
@role_required(ROLE_PENGEPUL)
def pengolahan():
    """Pengolahan batch material sesuai urutan BR-18 (FR-17)."""
    collector = g.current_user
    profile = _ensure_collector_profile(collector)

    if request.method == "POST":
        material = (request.form.get("material") or "").strip()
        weight_raw = (request.form.get("weight") or "").strip().replace(",", ".")
        try:
            weight = Decimal(weight_raw)
            batch = create_processing_batch(collector, material, weight)
            flash(f"Batch #{batch.batch_code} ({material}, {weight} kg) dimulai pada tahap Diterima.", "success")
        except (InvalidOperation, ValueError):
            flash("Masukkan berat batch yang valid (> 0 kg).", "danger")
        except BusinessRuleError as exc:
            flash(str(exc), "danger")
        return redirect(url_for("pengepul.pengolahan"))

    batches = (
        ProcessingBatch.query.filter_by(collector_id=collector.id)
        .order_by(ProcessingBatch.created_at.desc())
        .all()
    )
    running_count = sum(1 for b in batches if b.stage != BATCH_STAGES[-1])
    ready_count = sum(1 for b in batches if b.stage == BATCH_STAGES[-1])
    total_weight = sum((Decimal(str(b.weight)) for b in batches), Decimal("0"))

    return render_template(
        "pengepul/pengolahan.html",
        profile=profile,
        batches=batches,
        running_count=running_count,
        ready_count=ready_count,
        total_weight=total_weight,
        materials=SUPPORTED_MATERIALS,
        stages=BATCH_STAGES,
    )


@pengepul_bp.route("/pengolahan/<int:batch_id>/lanjut", methods=["POST"])
@role_required(ROLE_PENGEPUL)
def lanjut_batch(batch_id: int):
    """Majukan batch tepat 1 tahap."""
    batch = db.get_or_404(ProcessingBatch, batch_id)
    try:
        updated = advance_batch_stage(batch, g.current_user)
        flash(f"Batch #{updated.batch_code} berlanjut ke tahap: {updated.stage}.", "success")
    except BusinessRuleError as exc:
        flash(str(exc), "danger")
    return redirect(url_for("pengepul.pengolahan"))


@pengepul_bp.route("/stok")
@role_required(ROLE_PENGEPUL)
def stok():
    """Daftar stok siap jual yang berasal dari batch selesai proses (FR-18)."""
    collector = g.current_user
    profile = _ensure_collector_profile(collector)
    stocks = (
        ReadyStock.query.filter_by(collector_id=collector.id)
        .order_by(ReadyStock.created_at.desc())
        .all()
    )
    total_ready_weight = sum((Decimal(str(s.weight)) for s in stocks), Decimal("0"))
    return render_template(
        "pengepul/stok.html",
        profile=profile,
        stocks=stocks,
        total_ready_weight=total_ready_weight,
    )


@pengepul_bp.route("/akun", methods=["GET", "POST"])
@role_required(ROLE_PENGEPUL)
def akun():
    """Profil usaha Pengepul dan ringkasan operasional sendiri (FR-18)."""
    collector = g.current_user
    profile = _ensure_collector_profile(collector)

    if request.method == "POST":
        business_name = (request.form.get("business_name") or "").strip()
        pic_name = (request.form.get("pic_name") or "").strip()
        phone = (request.form.get("phone") or "").strip()
        warehouse_address = (request.form.get("warehouse_address") or "").strip()
        operating_area = (request.form.get("operating_area") or "").strip()
        chosen_materials = [m for m in request.form.getlist("materials") if m in SUPPORTED_MATERIALS]

        if not business_name or not pic_name:
            flash("Nama usaha dan penanggung jawab wajib diisi.", "danger")
        else:
            profile.business_name = business_name
            profile.pic_name = pic_name
            profile.phone = phone
            profile.warehouse_address = warehouse_address
            profile.operating_area = operating_area
            if chosen_materials:
                profile.accepted_materials_csv = ",".join(chosen_materials)
            collector.name = pic_name
            collector.phone = phone
            db.session.commit()
            flash("Profil usaha berhasil diperbarui.", "success")
        return redirect(url_for("pengepul.akun"))

    handled_deposits = (
        Deposit.query.filter_by(collector_id=collector.id)
        .order_by(Deposit.created_at.desc())
        .all()
    )
    completed_pickups = PickupRequest.query.filter_by(
        collector_id=collector.id, status=PICKUP_STATUS_COMPLETED
    ).count()
    total_collected_weight = sum((Decimal(str(d.actual_weight)) for d in handled_deposits), Decimal("0"))

    return render_template(
        "pengepul/akun.html",
        profile=profile,
        handled_deposits=handled_deposits,
        completed_pickups=completed_pickups,
        total_collected_weight=total_collected_weight,
        materials=SUPPORTED_MATERIALS,
    )
