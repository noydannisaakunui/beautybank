"""Blueprint portal Admin: Dashboard, Konten, Lokasi, Poin, Mitra, Laporan (FR-20)."""

from __future__ import annotations

import csv
import io

from flask import Blueprint, Response, flash, g, redirect, render_template, request, url_for

from beautybank.constants import (
    ARTICLE_STATUS_DRAFT,
    ARTICLE_STATUS_PUBLISHED,
    EDUCATION_TOPICS,
    LOCATION_STATUS_ACTIVE,
    LOCATION_STATUS_INACTIVE,
    PARTNER_STATUS_APPROVED,
    PARTNER_STATUS_PENDING,
    PARTNER_STATUS_REJECTED,
    ROLE_ADMIN,
    ROLE_BRAND,
    ROLE_PENGEPUL,
    SUPPORTED_MATERIALS,
)
from beautybank.extensions import db
from beautybank.models import (
    Article,
    AuditLog,
    BrandProfile,
    CollectorProfile,
    Deposit,
    Location,
    PartnerApplication,
    PointRate,
    Reward,
    utc_now,
)
from beautybank.services.points import ensure_default_point_rates, get_all_point_rates
from beautybank.services.transactions import compute_platform_impact
from beautybank.utils.audit import log_audit
from beautybank.utils.auth import role_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/")
@admin_bp.route("/dashboard")
@role_required(ROLE_ADMIN)
def dashboard():
    impact = compute_platform_impact("all")
    recent_deposits = Deposit.query.order_by(Deposit.created_at.desc()).limit(8).all()
    collectors = CollectorProfile.query.order_by(CollectorProfile.business_name.asc()).limit(5).all()

    total_rewards = Reward.query.count()
    available_rewards = Reward.query.filter(Reward.active.is_(True), Reward.stock > 0).count()
    reward_availability_pct = int(round((available_rewards / total_rewards) * 100)) if total_rewards else 0
    recent_audits = AuditLog.query.order_by(AuditLog.timestamp.desc()).limit(6).all()

    return render_template(
        "admin/dashboard.html",
        impact=impact,
        recent_deposits=recent_deposits,
        collectors=collectors,
        reward_availability_pct=reward_availability_pct,
        recent_audits=recent_audits,
    )


# ---------------------------------------------------------------------------
# Konten (Artikel Edukasi)
# ---------------------------------------------------------------------------


@admin_bp.route("/konten", methods=["GET", "POST"])
@role_required(ROLE_ADMIN)
def content():
    if request.method == "POST":
        article_id = request.form.get("article_id", type=int)
        title = (request.form.get("title") or "").strip()
        topic = (request.form.get("topic") or "Pemilahan").strip()
        summary = (request.form.get("summary") or "").strip()
        content_body = (request.form.get("content") or "").strip()
        read_minutes = request.form.get("read_minutes", default=3, type=int)
        status = (request.form.get("status") or ARTICLE_STATUS_DRAFT).strip()

        if topic not in EDUCATION_TOPICS:
            topic = EDUCATION_TOPICS[0]
        if status not in (ARTICLE_STATUS_DRAFT, ARTICLE_STATUS_PUBLISHED):
            status = ARTICLE_STATUS_DRAFT

        if not title or not content_body:
            flash("Judul dan isi artikel wajib diisi.", "danger")
        else:
            if article_id:
                article = db.get_or_404(Article, article_id)
                article.title = title
                article.topic = topic
                article.summary = summary
                article.content = content_body
                article.read_minutes = max(1, read_minutes)
                if status == ARTICLE_STATUS_PUBLISHED and article.status != ARTICLE_STATUS_PUBLISHED:
                    article.published_at = utc_now()
                article.status = status
                db.session.commit()
                flash("Artikel berhasil diperbarui.", "success")
            else:
                article = Article(
                    title=title,
                    topic=topic,
                    summary=summary,
                    content=content_body,
                    read_minutes=max(1, read_minutes),
                    status=status,
                    published_at=utc_now() if status == ARTICLE_STATUS_PUBLISHED else None,
                    author_id=g.current_user.id,
                )
                db.session.add(article)
                db.session.commit()
                flash("Artikel baru berhasil disimpan.", "success")
        return redirect(url_for("admin.content"))

    articles = Article.query.order_by(Article.created_at.desc()).all()
    edit_id = request.args.get("edit", type=int)
    edit_article = db.session.get(Article, edit_id) if edit_id else None
    return render_template(
        "admin/content.html",
        articles=articles,
        topics=EDUCATION_TOPICS,
        edit_article=edit_article,
    )


@admin_bp.route("/konten/<int:article_id>/status", methods=["POST"])
@role_required(ROLE_ADMIN)
def toggle_article_status(article_id: int):
    article = db.get_or_404(Article, article_id)
    if article.status == ARTICLE_STATUS_PUBLISHED:
        article.status = ARTICLE_STATUS_DRAFT
    else:
        article.status = ARTICLE_STATUS_PUBLISHED
        article.published_at = utc_now()
    db.session.commit()
    flash(f"Status artikel diubah menjadi {article.status}.", "success")
    return redirect(url_for("admin.content"))


@admin_bp.route("/konten/<int:article_id>/hapus", methods=["POST"])
@role_required(ROLE_ADMIN)
def delete_article(article_id: int):
    article = db.get_or_404(Article, article_id)
    db.session.delete(article)
    db.session.commit()
    flash("Artikel berhasil dihapus.", "success")
    return redirect(url_for("admin.content"))


# ---------------------------------------------------------------------------
# Lokasi Drop-box & Pengepul
# ---------------------------------------------------------------------------


@admin_bp.route("/lokasi", methods=["GET", "POST"])
@role_required(ROLE_ADMIN)
def locations():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        address = (request.form.get("address") or "").strip()
        closing_time = (request.form.get("closing_time") or "16.00").strip()
        location_type = (request.form.get("location_type") or "Drop-box").strip()
        chosen_materials = [m for m in request.form.getlist("materials") if m in SUPPORTED_MATERIALS]
        lat_raw = (request.form.get("lat") or "").strip()
        lng_raw = (request.form.get("lng") or "").strip()

        lat = float(lat_raw) if lat_raw else None
        lng = float(lng_raw) if lng_raw else None

        if not name or not address:
            flash("Nama titik dan alamat/patokan wajib diisi.", "danger")
        elif not chosen_materials:
            flash("Pilih minimal satu material yang diterima.", "danger")
        else:
            loc = Location(
                name=name,
                address=address,
                lat=lat,
                lng=lng,
                accepted_materials_csv=",".join(chosen_materials),
                opening_hours=f"08.00 - {closing_time}",
                closing_time=closing_time,
                status=LOCATION_STATUS_ACTIVE,
                location_type=location_type if location_type in ("Drop-box", "Pengepul") else "Drop-box",
            )
            db.session.add(loc)
            db.session.flush()
            log_audit(g.current_user.id, "create_location", "Location", loc.id, after=loc.to_dict())
            db.session.commit()
            flash(f"Titik lokasi '{loc.name}' berhasil ditambahkan.", "success")
        return redirect(url_for("admin.locations"))

    all_locations = Location.query.order_by(Location.created_at.desc()).all()
    locations_json = [loc.to_dict() for loc in all_locations]
    return render_template(
        "admin/locations.html",
        locations=all_locations,
        locations_json=locations_json,
        materials=SUPPORTED_MATERIALS,
    )


@admin_bp.route("/lokasi/<int:location_id>/toggle", methods=["POST"])
@role_required(ROLE_ADMIN)
def toggle_location(location_id: int):
    loc = db.get_or_404(Location, location_id)
    before = {"status": loc.status}
    loc.status = LOCATION_STATUS_INACTIVE if loc.status == LOCATION_STATUS_ACTIVE else LOCATION_STATUS_ACTIVE
    log_audit(g.current_user.id, "toggle_location", "Location", loc.id, before=before, after={"status": loc.status})
    db.session.commit()
    flash(f"Lokasi '{loc.name}' kini berstatus {loc.status}.", "success")
    return redirect(url_for("admin.locations"))


@admin_bp.route("/lokasi/<int:location_id>/hapus", methods=["POST"])
@role_required(ROLE_ADMIN)
def delete_location(location_id: int):
    loc = db.get_or_404(Location, location_id)
    if Deposit.query.filter_by(location_id=loc.id).first() is not None:
        loc.status = LOCATION_STATUS_INACTIVE
        log_audit(g.current_user.id, "deactivate_location_with_history", "Location", loc.id)
        db.session.commit()
        flash("Lokasi memiliki riwayat setoran sehingga dinonaktifkan (bukan dihapus permanen).", "warning")
    else:
        log_audit(g.current_user.id, "delete_location", "Location", loc.id, before=loc.to_dict())
        db.session.delete(loc)
        db.session.commit()
        flash("Lokasi berhasil dihapus.", "success")
    return redirect(url_for("admin.locations"))


# ---------------------------------------------------------------------------
# Aturan Tarif Poin (BR-06)
# ---------------------------------------------------------------------------


@admin_bp.route("/poin", methods=["GET", "POST"])
@role_required(ROLE_ADMIN)
def points():
    ensure_default_point_rates()

    if request.method == "POST":
        before_rates = get_all_point_rates()
        new_rates = {}
        invalid = False
        for material in SUPPORTED_MATERIALS:
            val = request.form.get(f"rate_{material}", type=int)
            if val is None or val <= 0:
                invalid = True
                break
            new_rates[material] = val

        if invalid:
            flash("Semua tarif poin per kg harus berupa angka bulat positif.", "danger")
        else:
            for material, rate_val in new_rates.items():
                row = PointRate.query.filter_by(material=material).first()
                row.points_per_kg = rate_val
                row.updated_by = g.current_user.id
            log_audit(
                g.current_user.id,
                "update_point_rates",
                "PointRate",
                "all",
                before=before_rates,
                after=new_rates,
            )
            db.session.commit()
            flash("Aturan tarif poin berhasil disimpan. Tarif baru berlaku untuk setoran baru saja.", "success")
        return redirect(url_for("admin.points"))

    rates = get_all_point_rates()
    return render_template("admin/points.html", rates=rates, materials=SUPPORTED_MATERIALS)


# ---------------------------------------------------------------------------
# Verifikasi Mitra (Pengepul & Brand)
# ---------------------------------------------------------------------------


@admin_bp.route("/mitra")
@role_required(ROLE_ADMIN)
def partners():
    applications = PartnerApplication.query.order_by(PartnerApplication.created_at.desc()).all()
    return render_template("admin/partners.html", applications=applications)


@admin_bp.route("/mitra/<int:app_id>/keputusan", methods=["POST"])
@role_required(ROLE_ADMIN)
def decide_partner(app_id: int):
    """Setujui atau tolak pengajuan mitra. Status terminal tidak dapat diubah ulang (FR-20, 9.1)."""
    application = db.get_or_404(PartnerApplication, app_id)
    if application.status != PARTNER_STATUS_PENDING:
        flash("Pengajuan mitra ini sudah diputuskan sebelumnya dan tidak dapat diubah ulang.", "warning")
        return redirect(url_for("admin.partners"))

    decision = request.form.get("decision", "")
    review_note = (request.form.get("review_note") or "").strip()
    before = {"status": application.status}

    if decision == "approve":
        application.status = PARTNER_STATUS_APPROVED
        application.user.status = "active"
        application.review_note = review_note or "Pengajuan disetujui Admin."
        application.reviewed_by = g.current_user.id
        application.reviewed_at = utc_now()

        if application.partner_type == ROLE_PENGEPUL and application.user.collector_profile is None:
            db.session.add(
                CollectorProfile(
                    user_id=application.user_id,
                    business_name=application.business_name,
                    pic_name=application.pic_name,
                    phone=application.phone,
                    warehouse_address=application.address,
                    operating_area=application.operating_area,
                    accepted_materials_csv=application.materials_csv,
                )
            )
        elif application.partner_type == ROLE_BRAND and application.user.brand_profile is None:
            db.session.add(
                BrandProfile(
                    user_id=application.user_id,
                    brand_name=application.business_name,
                    contact_email=application.email,
                    website=application.website,
                    is_active=True,
                )
            )
        flash(f"Pengajuan mitra '{application.business_name}' disetujui.", "success")

    elif decision == "reject":
        application.status = PARTNER_STATUS_REJECTED
        application.user.status = "rejected"
        application.review_note = review_note or "Dokumen atau persyaratan belum memenuhi ketentuan."
        application.reviewed_by = g.current_user.id
        application.reviewed_at = utc_now()
        flash(f"Pengajuan mitra '{application.business_name}' ditolak.", "info")
    else:
        flash("Keputusan tidak valid.", "danger")
        return redirect(url_for("admin.partners"))

    log_audit(
        g.current_user.id,
        f"partner_{decision}",
        "PartnerApplication",
        application.id,
        before=before,
        after={"status": application.status, "note": application.review_note},
    )
    db.session.commit()
    return redirect(url_for("admin.partners"))


# ---------------------------------------------------------------------------
# Laporan & Ekspor CSV
# ---------------------------------------------------------------------------


@admin_bp.route("/laporan")
@role_required(ROLE_ADMIN)
def reports():
    period = request.args.get("periode", "month").strip()
    if period not in ("month", "3months", "year", "all"):
        period = "month"
    impact = compute_platform_impact(period)
    return render_template("admin/reports.html", impact=impact, selected_period=period)


@admin_bp.route("/laporan/unduh")
@role_required(ROLE_ADMIN)
def export_report():
    """Unduh laporan material, berat, dan poin keluar dalam format CSV."""
    period = request.args.get("periode", "month").strip()
    if period not in ("month", "3months", "year", "all"):
        period = "month"

    impact = compute_platform_impact(period)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Material", "Berat Terkumpul (kg)", "Poin Keluar", "Persentase (%)"])
    for row in impact["composition"]:
        writer.writerow([row["material"], f"{row['weight']:.2f}", row["points"], row["percent"]])
    writer.writerow(["TOTAL", f"{impact['total_weight']:.2f}", impact["total_points_issued"], 100 if impact["total_weight"] > 0 else 0])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename=laporan-beautybank-{period}.csv"},
    )
