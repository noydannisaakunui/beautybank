"""Blueprint area Penyetor (Dashboard, Scan, Setoran/Jemput, Hadiah, Donasi, Akun)."""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from beautybank.constants import (
    ARTICLE_STATUS_PUBLISHED,
    JAKARTA_TZ,
    LEVEL_THRESHOLDS,
    LOCATION_STATUS_ACTIVE,
    ROLE_PENYETOR,
    SUPPORTED_MATERIALS,
)
from beautybank.extensions import db
from beautybank.models import (
    Article,
    BrandProfile,
    Deposit,
    DonationProgram,
    Location,
    PickupRequest,
    PointLedger,
    Redemption,
    Reward,
    ScanRecord,
    User,
)
from beautybank.services.ai_scan import ScanServiceError, analyze_packaging_photo
from beautybank.services.points import get_user_point_summary
from beautybank.services.transactions import (
    BusinessRuleError,
    compute_platform_impact,
    create_pickup_request,
    donate_points,
    redeem_reward,
)
from beautybank.utils.auth import role_required
from beautybank.utils.files import FileUploadError, resolve_upload_path, save_image_upload

penyetor_bp = Blueprint("penyetor", __name__, url_prefix="/penyetor")


@penyetor_bp.route("/dashboard")
@role_required(ROLE_PENYETOR)
def dashboard():
    """Dashboard Penyetor sesuai FR-02 dan prototype penyetor-beranda."""
    user = g.current_user
    point_summary = get_user_point_summary(user.id)
    nearest_location = Location.query.filter_by(status=LOCATION_STATUS_ACTIVE).order_by(Location.name.asc()).first()
    popular_article = (
        Article.query.filter_by(status=ARTICLE_STATUS_PUBLISHED)
        .order_by(Article.published_at.desc(), Article.created_at.desc())
        .first()
    )
    brands = BrandProfile.query.filter_by(is_active=True).order_by(BrandProfile.brand_name.asc()).limit(4).all()
    impact = compute_platform_impact("all")

    return render_template(
        "penyetor/dashboard.html",
        point_summary=point_summary,
        nearest_location=nearest_location,
        popular_article=popular_article,
        brands=brands,
        impact=impact,
    )


@penyetor_bp.route("/scan", methods=["GET", "POST"])
@role_required(ROLE_PENYETOR)
def scan():
    """Scan kemasan berbasis foto (FR-04). Tab barcode hanya placeholder 'segera hadir'."""
    scan_result = None
    error_message = None

    if request.method == "POST":
        photo = request.files.get("photo")
        try:
            rel_path = save_image_upload(photo, category="scans")
            full_path = resolve_upload_path(rel_path)
            result = analyze_packaging_photo(full_path, original_filename=photo.filename or "")

            record = ScanRecord(
                user_id=g.current_user.id,
                image_path=rel_path,
                predicted_product=result["predicted_product"],
                predicted_material=result["predicted_material"],
                predicted_status=result["predicted_status"],
                confidence=result["confidence"],
                instructions=result["instructions"],
                is_confident=result["is_confident"],
            )
            db.session.add(record)
            db.session.commit()
            scan_result = record
        except (FileUploadError, ScanServiceError) as exc:
            error_message = str(exc)

    return render_template(
        "penyetor/scan.html",
        scan_result=scan_result,
        error_message=error_message,
    )


@penyetor_bp.route("/setoran")
@role_required(ROLE_PENYETOR)
def deposits():
    """Halaman Setoran Saya dengan tab Setoran, Jemput, Riwayat, dan modal Ajukan Jemput (FR-06, FR-07)."""
    user = g.current_user
    active_tab = request.args.get("tab", "setoran")
    if active_tab not in ("setoran", "jemput", "riwayat"):
        active_tab = "setoran"

    user_deposits = (
        Deposit.query.filter_by(user_id=user.id)
        .order_by(Deposit.created_at.desc())
        .all()
    )
    user_pickups = (
        PickupRequest.query.filter_by(user_id=user.id)
        .order_by(PickupRequest.created_at.desc())
        .all()
    )
    active_pickup = user_pickups[0] if user_pickups else None
    point_summary = get_user_point_summary(user.id)

    return render_template(
        "penyetor/deposits.html",
        active_tab=active_tab,
        deposits=user_deposits,
        pickups=user_pickups,
        active_pickup=active_pickup,
        point_summary=point_summary,
        materials=SUPPORTED_MATERIALS,
        open_modal=request.args.get("ajukan") == "1",
    )


@penyetor_bp.route("/jemput", methods=["POST"])
@role_required(ROLE_PENYETOR)
def submit_pickup():
    """Proses form pengajuan penjemputan (FR-07, BR-02)."""
    user = g.current_user
    material = (request.form.get("material") or "").strip()
    weight_raw = (request.form.get("estimated_weight") or "").strip().replace(",", ".")
    address = (request.form.get("address") or "").strip()
    requested_raw = (request.form.get("requested_at") or "").strip()
    note = (request.form.get("note") or "").strip()

    try:
        estimated_weight = Decimal(weight_raw)
    except (InvalidOperation, ValueError):
        flash("Masukkan perkiraan berat dalam angka yang valid (minimal 2 kg).", "danger")
        return redirect(url_for("penyetor.deposits", tab="jemput", ajukan="1"))

    try:
        # Input HTML datetime-local berasal dari zona waktu lokal pengguna (WIB)
        local_dt = datetime.fromisoformat(requested_raw)
        if local_dt.tzinfo is None:
            local_dt = local_dt.replace(tzinfo=JAKARTA_TZ)
        requested_utc = local_dt.astimezone(timezone.utc).replace(tzinfo=None)
    except ValueError:
        flash("Pilih tanggal dan waktu penjemputan yang valid.", "danger")
        return redirect(url_for("penyetor.deposits", tab="jemput", ajukan="1"))

    image_path = None
    photo = request.files.get("photo")
    if photo and photo.filename:
        try:
            image_path = save_image_upload(photo, category="pickups")
        except FileUploadError as exc:
            flash(str(exc), "danger")
            return redirect(url_for("penyetor.deposits", tab="jemput", ajukan="1"))
    else:
        flash("Foto kemasan wajib diunggah saat mengajukan penjemputan.", "danger")
        return redirect(url_for("penyetor.deposits", tab="jemput", ajukan="1"))

    try:
        pickup = create_pickup_request(
            user=user,
            material=material,
            estimated_weight=estimated_weight,
            address=address,
            requested_at=requested_utc,
            note=note,
            image_path=image_path,
        )
        flash(
            f"Permintaan jemput #{pickup.request_code} berhasil diajukan. Jadwal akan dikonfirmasi Pengepul.",
            "success",
        )
    except BusinessRuleError as exc:
        flash(str(exc), "danger")
        return redirect(url_for("penyetor.deposits", tab="jemput", ajukan="1"))

    return redirect(url_for("penyetor.deposits", tab="jemput"))


@penyetor_bp.route("/hadiah")
@role_required(ROLE_PENYETOR)
def rewards():
    """Katalog Hadiah & Donasi dengan filter Semua, Voucher, Produk, Donasi (FR-09, FR-10)."""
    user = g.current_user
    category = request.args.get("kategori", "Semua").strip()
    if category not in ("Semua", "Voucher", "Produk", "Donasi"):
        category = "Semua"

    point_summary = get_user_point_summary(user.id)

    reward_items = []
    if category in ("Semua", "Voucher", "Produk"):
        q = Reward.query.filter_by(active=True)
        if category in ("Voucher", "Produk"):
            q = q.filter_by(reward_type=category)
        reward_items = q.order_by(Reward.point_cost.asc()).all()

    donation_programs = []
    if category in ("Semua", "Donasi"):
        donation_programs = (
            DonationProgram.query.filter_by(active=True)
            .order_by(DonationProgram.name.asc())
            .all()
        )

    return render_template(
        "penyetor/rewards.html",
        category=category,
        point_summary=point_summary,
        rewards=reward_items,
        donation_programs=donation_programs,
    )


@penyetor_bp.route("/hadiah/<int:reward_id>/tukar", methods=["POST"])
@role_required(ROLE_PENYETOR)
def redeem(reward_id: int):
    """Tukarkan poin dengan voucher/produk (atomik)."""
    try:
        redemption = redeem_reward(g.current_user, reward_id)
        flash(
            f"Penukaran berhasil! Kode voucher Anda: {redemption.voucher_code}. Cek di menu Voucher Saya.",
            "success",
        )
    except BusinessRuleError as exc:
        flash(str(exc), "danger")
    return redirect(url_for("penyetor.rewards"))


@penyetor_bp.route("/donasi/<int:program_id>", methods=["POST"])
@role_required(ROLE_PENYETOR)
def donate(program_id: int):
    """Donasikan poin ke program donasi aktif (FR-10)."""
    raw_points = (request.form.get("points") or "").strip()
    try:
        points = int(raw_points)
    except ValueError:
        flash("Masukkan jumlah poin donasi dalam bilangan bulat positif.", "danger")
        return redirect(url_for("penyetor.rewards", kategori="Donasi"))

    try:
        donation = donate_points(g.current_user, program_id, points)
        flash(f"Terima kasih! Donasi sebesar {donation.points} poin berhasil dicatat.", "success")
    except BusinessRuleError as exc:
        flash(str(exc), "danger")
    return redirect(url_for("penyetor.rewards", kategori="Donasi"))


@penyetor_bp.route("/akun")
@role_required(ROLE_PENYETOR)
def account():
    """Halaman Akun Penyetor (profil, level, saldo, voucher saya, riwayat poin, edit profil, FR-11)."""
    user = g.current_user
    section = request.args.get("bagian", "ringkasan")
    point_summary = get_user_point_summary(user.id)
    vouchers = Redemption.query.filter_by(user_id=user.id).order_by(Redemption.redeemed_at.desc()).all()
    ledger = PointLedger.query.filter_by(user_id=user.id).order_by(PointLedger.created_at.desc()).limit(50).all()

    return render_template(
        "penyetor/account.html",
        section=section,
        point_summary=point_summary,
        vouchers=vouchers,
        ledger=ledger,
        levels=LEVEL_THRESHOLDS,
    )


@penyetor_bp.route("/akun/profil", methods=["POST"])
@role_required(ROLE_PENYETOR)
def update_profile():
    """Perbarui profil Penyetor (tidak bisa mengubah saldo/level/riwayat, FR-11)."""
    user = g.current_user
    name = (request.form.get("name") or "").strip()
    phone = (request.form.get("phone") or "").strip()
    address = (request.form.get("address") or "").strip()
    new_email = (request.form.get("email") or "").strip().lower()

    if not name:
        flash("Nama tidak boleh kosong.", "danger")
        return redirect(url_for("penyetor.account", bagian="profil"))

    if new_email and new_email != user.email:
        if "@" not in new_email or "." not in new_email:
            flash("Format email tidak valid.", "danger")
            return redirect(url_for("penyetor.account", bagian="profil"))
        exists = User.query.filter(User.email == new_email, User.id != user.id).first()
        if exists:
            flash("Email tersebut sudah digunakan oleh akun lain.", "danger")
            return redirect(url_for("penyetor.account", bagian="profil"))
        user.email = new_email

    user.name = name
    user.phone = phone
    user.address = address
    db.session.commit()
    flash("Profil Anda berhasil diperbarui.", "success")
    return redirect(url_for("penyetor.account", bagian="profil"))
