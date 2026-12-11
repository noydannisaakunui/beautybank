"""Blueprint portal Brand: Dashboard, Voucher, Penukaran, Statistik, Profil (FR-19)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from beautybank.constants import DEPOSIT_STATUS_COMPLETED, PRODUCT_CATEGORIES, ROLE_BRAND, SUPPORTED_MATERIALS
from beautybank.extensions import db
from beautybank.models import BrandProfile, Deposit, Redemption, Reward, User
from beautybank.services.transactions import BusinessRuleError, mark_voucher_used
from beautybank.utils.auth import role_required

brand_bp = Blueprint("brand", __name__, url_prefix="/brand")


def _ensure_brand_profile(user: User) -> BrandProfile:
    if user.brand_profile is not None:
        return user.brand_profile
    app_data = user.partner_application
    profile = BrandProfile(
        user_id=user.id,
        brand_name=app_data.business_name if app_data else user.name,
        contact_email=app_data.email if app_data else user.email,
        website=app_data.website if app_data else "",
        is_active=True,
    )
    db.session.add(profile)
    db.session.commit()
    return profile


def _compute_brand_metrics(profile: BrandProfile) -> dict:
    """Hitung KPI dan statistik khusus transaksi terkait brand ini (FR-19)."""
    brand_rewards = Reward.query.filter_by(brand_id=profile.id).all()
    reward_ids = [r.id for r in brand_rewards]

    redemptions = (
        Redemption.query.filter(Redemption.reward_id.in_(reward_ids))
        .order_by(Redemption.redeemed_at.desc())
        .all()
        if reward_ids
        else []
    )
    unique_depositors = len({r.user_id for r in redemptions})

    # Setoran terverifikasi yang mencatat nama brand atau berasal dari penukar voucher brand
    depositor_ids = {r.user_id for r in redemptions}
    brand_deposits = (
        Deposit.query.filter(
            Deposit.verified_status == DEPOSIT_STATUS_COMPLETED,
            (Deposit.product_note.ilike(f"%{profile.brand_name}%"))
            | (Deposit.user_id.in_(depositor_ids) if depositor_ids else False),
        ).all()
    )

    total_items = sum((d.item_count for d in brand_deposits), 0)
    total_weight = sum((Decimal(str(d.actual_weight)) for d in brand_deposits), Decimal("0"))

    composition = []
    for material in SUPPORTED_MATERIALS:
        w = sum((Decimal(str(d.actual_weight)) for d in brand_deposits if d.material == material), Decimal("0"))
        pct = int(round((float(w) / float(total_weight)) * 100)) if total_weight > 0 else 0
        composition.append({"material": material, "weight": w, "percent": pct})

    return {
        "rewards": brand_rewards,
        "redemptions": redemptions,
        "total_items": total_items,
        "total_weight": total_weight,
        "vouchers_redeemed": len(redemptions),
        "active_depositors": unique_depositors,
        "composition": composition,
    }


@brand_bp.route("/")
@brand_bp.route("/dashboard")
@role_required(ROLE_BRAND)
def dashboard():
    profile = _ensure_brand_profile(g.current_user)
    metrics = _compute_brand_metrics(profile)
    return render_template("brand/dashboard.html", profile=profile, metrics=metrics)


@brand_bp.route("/voucher", methods=["GET", "POST"])
@role_required(ROLE_BRAND)
def vouchers():
    profile = _ensure_brand_profile(g.current_user)

    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        reward_type = (request.form.get("reward_type") or "Voucher").strip()
        description = (request.form.get("description") or "").strip()
        terms = (request.form.get("terms") or "").strip()
        point_cost = request.form.get("point_cost", type=int)
        stock = request.form.get("stock", type=int)
        expiry_raw = (request.form.get("expiry_date") or "").strip()

        if reward_type not in ("Voucher", "Produk"):
            reward_type = "Voucher"

        expiry_dt = None
        if expiry_raw:
            try:
                expiry_dt = date.fromisoformat(expiry_raw)
            except ValueError:
                flash("Format tanggal kedaluwarsa tidak valid.", "danger")
                return redirect(url_for("brand.vouchers"))

        if not name:
            flash("Nama voucher wajib diisi.", "danger")
        elif point_cost is None or point_cost <= 0:
            flash("Kebutuhan poin harus lebih dari 0.", "danger")
        elif stock is None or stock < 0:
            flash("Stok voucher tidak boleh negatif.", "danger")
        else:
            reward = Reward(
                brand_id=profile.id,
                name=name,
                description=description or f"Voucher resmi dari {profile.brand_name}",
                reward_type=reward_type,
                point_cost=point_cost,
                stock=stock,
                active=True,
                terms=terms,
                expiry_date=expiry_dt,
            )
            db.session.add(reward)
            db.session.commit()
            flash(f"Voucher '{reward.name}' berhasil ditambahkan.", "success")
        return redirect(url_for("brand.vouchers"))

    items = Reward.query.filter_by(brand_id=profile.id).order_by(Reward.created_at.desc()).all()
    return render_template("brand/vouchers.html", profile=profile, rewards=items)


@brand_bp.route("/voucher/<int:reward_id>/toggle", methods=["POST"])
@role_required(ROLE_BRAND)
def toggle_voucher(reward_id: int):
    profile = _ensure_brand_profile(g.current_user)
    reward = Reward.query.filter_by(id=reward_id, brand_id=profile.id).first_or_404()
    reward.active = not reward.active
    db.session.commit()
    status_label = "diaktifkan" if reward.active else "dinonaktifkan"
    flash(f"Voucher '{reward.name}' berhasil {status_label}.", "success")
    return redirect(url_for("brand.vouchers"))


@brand_bp.route("/penukaran")
@role_required(ROLE_BRAND)
def redemptions():
    profile = _ensure_brand_profile(g.current_user)
    metrics = _compute_brand_metrics(profile)
    return render_template("brand/redemptions.html", profile=profile, redemptions=metrics["redemptions"])


@brand_bp.route("/penukaran/<int:redemption_id>/gunakan", methods=["POST"])
@role_required(ROLE_BRAND)
def use_redemption(redemption_id: int):
    try:
        redemption = mark_voucher_used(redemption_id, g.current_user)
        flash(f"Voucher {redemption.voucher_code} telah ditandai digunakan.", "success")
    except BusinessRuleError as exc:
        flash(str(exc), "danger")
    return redirect(url_for("brand.redemptions"))


@brand_bp.route("/statistik")
@role_required(ROLE_BRAND)
def statistics():
    profile = _ensure_brand_profile(g.current_user)
    metrics = _compute_brand_metrics(profile)
    return render_template("brand/statistics.html", profile=profile, metrics=metrics)


@brand_bp.route("/profil", methods=["GET", "POST"])
@role_required(ROLE_BRAND)
def profile():
    brand_profile = _ensure_brand_profile(g.current_user)
    if request.method == "POST":
        brand_name = (request.form.get("brand_name") or "").strip()
        contact_email = (request.form.get("contact_email") or "").strip()
        website = (request.form.get("website") or "").strip()
        category = (request.form.get("category") or "Skincare").strip()
        program_summary = (request.form.get("program_summary") or "").strip()

        if not brand_name:
            flash("Nama brand wajib diisi.", "danger")
        else:
            brand_profile.brand_name = brand_name
            brand_profile.contact_email = contact_email
            brand_profile.website = website
            if category in PRODUCT_CATEGORIES:
                brand_profile.category = category
            if program_summary:
                brand_profile.program_summary = program_summary
            db.session.commit()
            flash("Profil brand berhasil disimpan.", "success")
        return redirect(url_for("brand.profile"))

    return render_template("brand/profile.html", profile=brand_profile, categories=PRODUCT_CATEGORIES)
