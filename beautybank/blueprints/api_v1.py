"""REST JSON API Beauty Bank pada prefix `/api/v1` (PRD Bagian 13).

Catatan:
- Semua mutasi dilindungi autentikasi sesi, RBAC per role, validasi server-side,
  dan token CSRF (via header `X-CSRF-Token` atau form field `_csrf_token`).
- Format respons konsisten: `{"data": ...}` saat sukses dan `{"error": ...}` saat gagal.
"""

from __future__ import annotations

import csv
import io
import secrets
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation

from flask import Blueprint, Response, g, jsonify, request, url_for

from beautybank.constants import (
    ARTICLE_STATUS_DRAFT,
    ARTICLE_STATUS_PUBLISHED,
    EDUCATION_TOPICS,
    JAKARTA_TZ,
    LOCATION_STATUS_ACTIVE,
    LOCATION_STATUS_INACTIVE,
    MIN_PASSWORD_LENGTH,
    PARTNER_STATUS_APPROVED,
    PARTNER_STATUS_PENDING,
    PARTNER_STATUS_REJECTED,
    PICKUP_STATUS_WAITING,
    PRODUCT_CATEGORIES,
    RESET_TOKEN_EXPIRY_MINUTES,
    ROLE_ADMIN,
    ROLE_BRAND,
    ROLE_PENGEPUL,
    ROLE_PENYETOR,
    SUPPORTED_MATERIALS,
)
from beautybank.extensions import db
from beautybank.models import (
    Article,
    BrandProfile,
    CollectorProfile,
    Deposit,
    DonationProgram,
    Location,
    PartnerApplication,
    PasswordResetToken,
    PickupRequest,
    PointLedger,
    PointRate,
    ProcessingBatch,
    Product,
    ReadyStock,
    Redemption,
    Reward,
    ScanRecord,
    User,
    utc_now,
)
from beautybank.services.ai_scan import ScanServiceError, analyze_packaging_photo
from beautybank.services.faq_bot import FaqServiceError, answer_faq_question
from beautybank.services.mailer import send_password_reset_email
from beautybank.services.points import ensure_default_point_rates, get_all_point_rates, get_user_point_summary
from beautybank.services.transactions import (
    BusinessRuleError,
    advance_batch_stage,
    complete_pickup_request,
    compute_platform_impact,
    create_pickup_request,
    create_processing_batch,
    create_verified_dropbox_deposit,
    donate_points,
    mark_voucher_used,
    redeem_reward,
    respond_pickup_request,
)
from beautybank.utils.audit import log_audit
from beautybank.utils.auth import (
    api_login_required,
    api_role_required,
    login_user_session,
    logout_user_session,
)
from beautybank.utils.files import FileUploadError, resolve_upload_path, save_image_upload, save_nib_upload

api_v1_bp = Blueprint("api_v1", __name__, url_prefix="/api/v1")


def _json_body() -> dict:
    return request.get_json(silent=True) or {}


def _ok(data, status: int = 200):
    return jsonify({"data": data}), status


def _err(message: str, status: int = 400):
    return jsonify({"error": message}), status


# ---------------------------------------------------------------------------
# 13.1 Auth
# ---------------------------------------------------------------------------


@api_v1_bp.route("/auth/register", methods=["POST"])
def api_register():
    payload = _json_body()
    name = (payload.get("nama") or payload.get("name") or "").strip()
    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""
    password_confirm = payload.get("password_confirm") or password

    if not name:
        return _err("Nama wajib diisi.")
    if "@" not in email or "." not in email:
        return _err("Format email tidak valid.")
    if User.query.filter_by(email=email).first():
        return _err("Email sudah terdaftar.", 409)
    if len(password) < MIN_PASSWORD_LENGTH:
        return _err(f"Kata sandi minimal {MIN_PASSWORD_LENGTH} karakter.")
    if password != password_confirm:
        return _err("Konfirmasi kata sandi tidak cocok.")

    user = User(name=name, email=email, role=ROLE_PENYETOR, status="active")
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    login_user_session(user)
    return _ok(user.to_public_dict(), 201)


@api_v1_bp.route("/auth/login", methods=["POST"])
def api_login():
    payload = _json_body()
    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""
    remember = bool(payload.get("remember", False))

    user = User.query.filter_by(email=email).first()
    if user is None or not user.check_password(password):
        return _err("Kredensial tidak valid.", 401)
    if user.status == "inactive":
        return _err("Akun dinonaktifkan.", 403)

    login_user_session(user, remember=remember)
    return _ok(user.to_public_dict())


@api_v1_bp.route("/auth/logout", methods=["POST"])
def api_logout():
    logout_user_session()
    return _ok({"logged_out": True})


@api_v1_bp.route("/auth/forgot-password", methods=["POST"])
def api_forgot_password():
    email = (_json_body().get("email") or "").strip().lower()
    if "@" not in email:
        return _err("Format email tidak valid.")
    user = User.query.filter_by(email=email).first()
    if user:
        token_str = secrets.token_urlsafe(32)
        db.session.add(
            PasswordResetToken(
                user_id=user.id,
                token=token_str,
                expires_at=utc_now() + timedelta(minutes=RESET_TOKEN_EXPIRY_MINUTES),
            )
        )
        db.session.commit()
        send_password_reset_email(user.email, url_for("auth.reset_password", token=token_str, _external=True))
    return _ok({"message": "Jika email terdaftar, tautan reset berlaku 15 menit telah dikirim."})


@api_v1_bp.route("/auth/reset-password", methods=["POST"])
def api_reset_password():
    payload = _json_body()
    token_str = (payload.get("token") or "").strip()
    new_password = payload.get("password") or ""
    confirm = payload.get("password_confirm") or ""

    reset_obj = PasswordResetToken.query.filter_by(token=token_str).first()
    if reset_obj is None or not reset_obj.is_valid:
        return _err("Token reset tidak valid atau sudah kedaluwarsa.", 400)
    if len(new_password) < MIN_PASSWORD_LENGTH:
        return _err(f"Kata sandi minimal {MIN_PASSWORD_LENGTH} karakter.")
    if new_password != confirm:
        return _err("Konfirmasi kata sandi tidak cocok.")

    reset_obj.user.set_password(new_password)
    reset_obj.used_at = utc_now()
    db.session.commit()
    return _ok({"reset": True})


@api_v1_bp.route("/partner-applications", methods=["POST"])
def api_create_partner_application():
    partner_type = (request.form.get("partner_type") or "").strip()
    if partner_type not in (ROLE_PENGEPUL, ROLE_BRAND):
        return _err("Jenis mitra harus 'pengepul' atau 'brand'.")

    business_name = (request.form.get("business_name") or "").strip()
    pic_name = (request.form.get("pic_name") or "").strip()
    email = (request.form.get("email") or "").strip().lower()
    phone = (request.form.get("phone") or "").strip()
    address = (request.form.get("address") or "").strip()
    password = request.form.get("password") or ""

    if not all([business_name, pic_name, email, phone, address]):
        return _err("Semua data identitas usaha wajib diisi.")
    if len(password) < MIN_PASSWORD_LENGTH:
        return _err(f"Kata sandi minimal {MIN_PASSWORD_LENGTH} karakter.")
    if User.query.filter_by(email=email).first():
        return _err("Email sudah terdaftar.", 409)

    try:
        nib_path = save_nib_upload(request.files.get("nib_document"))
    except FileUploadError as exc:
        return _err(str(exc), 400)

    user = User(name=pic_name, email=email, phone=phone, address=address, role=partner_type, status="pending")
    user.set_password(password)
    db.session.add(user)
    db.session.flush()

    app_record = PartnerApplication(
        user_id=user.id,
        partner_type=partner_type,
        business_name=business_name,
        pic_name=pic_name,
        email=email,
        phone=phone,
        address=address,
        operating_area=(request.form.get("operating_area") or address).strip(),
        materials_csv=",".join(request.form.getlist("materials") or SUPPORTED_MATERIALS),
        website=(request.form.get("website") or "").strip(),
        nib_file_path=nib_path,
        status=PARTNER_STATUS_PENDING,
    )
    db.session.add(app_record)
    db.session.commit()
    login_user_session(user)

    return _ok({"id": app_record.id, "status": app_record.status, "estimated_days": "1-3 hari kerja"}, 201)


@api_v1_bp.route("/partner-applications/me", methods=["GET"])
@api_login_required
def api_my_partner_application():
    app_record = g.current_user.partner_application
    if app_record is None:
        return _err("Pengajuan mitra tidak ditemukan.", 404)
    return _ok(
        {
            "id": app_record.id,
            "partner_type": app_record.partner_type,
            "business_name": app_record.business_name,
            "status": app_record.status,
            "review_note": app_record.review_note,
            "created_at": app_record.created_at.isoformat(),
        }
    )


# ---------------------------------------------------------------------------
# 13.2 Public Data
# ---------------------------------------------------------------------------


@api_v1_bp.route("/products", methods=["GET"])
def api_products():
    category = (request.args.get("kategori") or "").strip()
    q = (request.args.get("q") or "").strip()
    query = Product.query.filter_by(is_active=True)
    if category and category != "Semua" and category in PRODUCT_CATEGORIES:
        query = query.filter_by(category=category)
    if q:
        like = f"%{q}%"
        query = query.filter(
            (Product.name.ilike(like)) | (Product.brand_name.ilike(like)) | (Product.material.ilike(like))
        )
    return _ok([p.to_dict() for p in query.order_by(Product.name.asc()).all()])


@api_v1_bp.route("/products/<int:product_id>", methods=["GET"])
def api_product_detail(product_id: int):
    product = Product.query.filter_by(id=product_id, is_active=True).first()
    if product is None:
        return _err("Produk tidak ditemukan.", 404)
    return _ok(product.to_dict())


@api_v1_bp.route("/scans/photo", methods=["POST"])
@api_role_required(ROLE_PENYETOR)
def api_scan_photo():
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
        return _ok({"id": record.id, **result})
    except FileUploadError as exc:
        return _err(str(exc), 400)
    except ScanServiceError as exc:
        return _err(str(exc), 503)


@api_v1_bp.route("/locations", methods=["GET"])
def api_locations():
    material = (request.args.get("material") or "").strip()
    active_locs = Location.query.filter_by(status=LOCATION_STATUS_ACTIVE).order_by(Location.name.asc()).all()
    if material and material != "Semua" and material in SUPPORTED_MATERIALS:
        active_locs = [loc for loc in active_locs if material in loc.accepted_materials]
    return _ok([loc.to_dict() for loc in active_locs])


@api_v1_bp.route("/locations/<int:location_id>", methods=["GET"])
def api_location_detail(location_id: int):
    loc = Location.query.filter_by(id=location_id, status=LOCATION_STATUS_ACTIVE).first()
    if loc is None:
        return _err("Lokasi tidak ditemukan atau tidak aktif.", 404)
    return _ok(loc.to_dict())


@api_v1_bp.route("/articles", methods=["GET"])
def api_articles():
    topic = (request.args.get("topik") or "").strip()
    query = Article.query.filter_by(status=ARTICLE_STATUS_PUBLISHED)
    if topic and topic != "Semua" and topic in EDUCATION_TOPICS:
        query = query.filter_by(topic=topic)
    items = query.order_by(Article.published_at.desc(), Article.created_at.desc()).all()
    return _ok(
        [
            {
                "id": a.id,
                "title": a.title,
                "topic": a.topic,
                "summary": a.summary,
                "read_minutes": a.read_minutes,
                "published_at": a.published_at.isoformat() if a.published_at else None,
            }
            for a in items
        ]
    )


@api_v1_bp.route("/articles/<int:article_id>", methods=["GET"])
def api_article_detail(article_id: int):
    article = Article.query.filter_by(id=article_id, status=ARTICLE_STATUS_PUBLISHED).first()
    if article is None:
        return _err("Artikel tidak ditemukan.", 404)
    return _ok(
        {
            "id": article.id,
            "title": article.title,
            "topic": article.topic,
            "summary": article.summary,
            "content": article.content,
            "read_minutes": article.read_minutes,
            "published_at": article.published_at.isoformat() if article.published_at else None,
        }
    )


@api_v1_bp.route("/impact", methods=["GET"])
def api_impact():
    period = (request.args.get("periode") or "all").strip()
    stats = compute_platform_impact(period)
    return _ok(
        {
            "total_items": stats["total_items"],
            "total_weight_kg": float(stats["total_weight"]),
            "total_deposits": stats["total_deposits"],
            "active_depositors": stats["active_depositors"],
            "active_dropboxes": stats["active_dropboxes"],
            "points_redeemed": stats["points_redeemed"],
            "composition": [
                {"material": c["material"], "weight_kg": float(c["weight"]), "percent": c["percent"]}
                for c in stats["composition"]
            ],
            "monthly": stats["monthly"],
        }
    )


@api_v1_bp.route("/brands", methods=["GET"])
def api_brands():
    brands = BrandProfile.query.filter_by(is_active=True).order_by(BrandProfile.brand_name.asc()).all()
    return _ok(
        [
            {
                "id": b.id,
                "brand_name": b.brand_name,
                "category": b.category,
                "program_summary": b.program_summary,
                "website": b.website,
            }
            for b in brands
        ]
    )


@api_v1_bp.route("/faq/chat", methods=["POST"])
def api_faq_chat():
    payload = _json_body()
    question = (payload.get("question") or "").strip()
    try:
        result = answer_faq_question(question)
        return _ok(result)
    except ValueError as exc:
        return _err(str(exc), 400)
    except FaqServiceError as exc:
        return _err(str(exc), 503)


# ---------------------------------------------------------------------------
# 13.3 Penyetor
# ---------------------------------------------------------------------------


@api_v1_bp.route("/me", methods=["GET", "PATCH"])
@api_login_required
def api_me():
    user = g.current_user
    if request.method == "PATCH":
        payload = _json_body()
        if "nama" in payload and str(payload["nama"]).strip():
            user.name = str(payload["nama"]).strip()
        if "phone" in payload:
            user.phone = str(payload["phone"]).strip()
        if "address" in payload:
            user.address = str(payload["address"]).strip()
        db.session.commit()
    return _ok(user.to_public_dict())


@api_v1_bp.route("/me/points", methods=["GET"])
@api_role_required(ROLE_PENYETOR)
def api_me_points():
    return _ok(get_user_point_summary(g.current_user.id))


@api_v1_bp.route("/me/points/ledger", methods=["GET"])
@api_role_required(ROLE_PENYETOR)
def api_me_points_ledger():
    entries = PointLedger.query.filter_by(user_id=g.current_user.id).order_by(PointLedger.created_at.desc()).all()
    return _ok(
        [
            {
                "id": e.id,
                "type": e.transaction_type,
                "reference_id": e.reference_id,
                "description": e.description,
                "credit": e.credit,
                "debit": e.debit,
                "balance_snapshot": e.balance_snapshot,
                "created_at": e.created_at.isoformat(),
            }
            for e in entries
        ]
    )


@api_v1_bp.route("/me/deposits", methods=["GET"])
@api_role_required(ROLE_PENYETOR)
def api_me_deposits():
    deposits = Deposit.query.filter_by(user_id=g.current_user.id).order_by(Deposit.created_at.desc()).all()
    return _ok(
        [
            {
                "id": d.id,
                "code": d.deposit_code,
                "source": d.source,
                "material": d.material,
                "actual_weight_kg": float(d.actual_weight),
                "points_awarded": d.points_awarded,
                "rate_snapshot": d.rate_snapshot,
                "status": d.verified_status,
                "created_at": d.created_at.isoformat(),
            }
            for d in deposits
        ]
    )


@api_v1_bp.route("/pickup-requests", methods=["GET", "POST"])
@api_role_required(ROLE_PENYETOR)
def api_pickup_requests():
    if request.method == "GET":
        items = PickupRequest.query.filter_by(user_id=g.current_user.id).order_by(PickupRequest.created_at.desc()).all()
        return _ok(
            [
                {
                    "id": p.id,
                    "code": p.request_code,
                    "material": p.material,
                    "estimated_weight_kg": float(p.estimated_weight),
                    "actual_weight_kg": float(p.actual_weight) if p.actual_weight is not None else None,
                    "address": p.address,
                    "requested_at": p.requested_at.isoformat(),
                    "status": p.status,
                }
                for p in items
            ]
        )

    data = request.form if request.files else _json_body()
    material = (data.get("material") or "").strip()
    address = (data.get("address") or "").strip()
    note = (data.get("note") or "").strip()
    try:
        estimated_weight = Decimal(str(data.get("estimated_weight", "0")))
    except (InvalidOperation, ValueError):
        return _err("Perkiraan berat tidak valid.")

    try:
        dt = datetime.fromisoformat(str(data.get("requested_at", "")))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=JAKARTA_TZ)
        requested_utc = dt.astimezone(timezone.utc).replace(tzinfo=None)
    except ValueError:
        return _err("Format tanggal/waktu tidak valid.")

    image_path = None
    if request.files.get("photo"):
        try:
            image_path = save_image_upload(request.files.get("photo"), category="pickups")
        except FileUploadError as exc:
            return _err(str(exc), 400)

    try:
        pickup = create_pickup_request(
            user=g.current_user,
            material=material,
            estimated_weight=estimated_weight,
            address=address,
            requested_at=requested_utc,
            note=note,
            image_path=image_path,
        )
        return _ok({"id": pickup.id, "code": pickup.request_code, "status": pickup.status}, 201)
    except BusinessRuleError as exc:
        return _err(str(exc), 400)


@api_v1_bp.route("/pickup-requests/<int:pickup_id>", methods=["GET"])
@api_role_required(ROLE_PENYETOR)
def api_pickup_request_detail(pickup_id: int):
    pickup = PickupRequest.query.filter_by(id=pickup_id, user_id=g.current_user.id).first()
    if pickup is None:
        return _err("Permintaan jemput tidak ditemukan.", 404)
    return _ok(
        {
            "id": pickup.id,
            "code": pickup.request_code,
            "material": pickup.material,
            "estimated_weight_kg": float(pickup.estimated_weight),
            "actual_weight_kg": float(pickup.actual_weight) if pickup.actual_weight is not None else None,
            "status": pickup.status,
            "timeline": [
                {"status": h.status, "note": h.note, "timestamp": h.timestamp.isoformat()}
                for h in pickup.history
            ],
        }
    )


@api_v1_bp.route("/rewards", methods=["GET"])
@api_role_required(ROLE_PENYETOR)
def api_rewards():
    items = Reward.query.filter_by(active=True).order_by(Reward.point_cost.asc()).all()
    return _ok(
        [
            {
                "id": r.id,
                "name": r.name,
                "partner": r.partner_label,
                "type": r.reward_type,
                "point_cost": r.point_cost,
                "stock": r.stock,
                "active": r.active,
            }
            for r in items
        ]
    )


@api_v1_bp.route("/redemptions", methods=["POST"])
@api_role_required(ROLE_PENYETOR)
def api_create_redemption():
    reward_id = _json_body().get("reward_id")
    if not isinstance(reward_id, int):
        return _err("reward_id wajib berupa integer.")
    try:
        redemption = redeem_reward(g.current_user, reward_id)
        return _ok(
            {
                "id": redemption.id,
                "voucher_code": redemption.voucher_code,
                "status": redemption.status,
                "point_cost": redemption.point_cost,
            },
            201,
        )
    except BusinessRuleError as exc:
        return _err(str(exc), 400)


@api_v1_bp.route("/me/redemptions", methods=["GET"])
@api_role_required(ROLE_PENYETOR)
def api_me_redemptions():
    items = Redemption.query.filter_by(user_id=g.current_user.id).order_by(Redemption.redeemed_at.desc()).all()
    return _ok(
        [
            {
                "id": r.id,
                "reward_name": r.reward.name,
                "voucher_code": r.voucher_code,
                "status": r.status,
                "redeemed_at": r.redeemed_at.isoformat(),
                "expiry_date": r.expiry_date.isoformat() if r.expiry_date else None,
            }
            for r in items
        ]
    )


@api_v1_bp.route("/donation-programs", methods=["GET"])
@api_role_required(ROLE_PENYETOR)
def api_donation_programs():
    programs = DonationProgram.query.filter_by(active=True).order_by(DonationProgram.name.asc()).all()
    return _ok(
        [
            {
                "id": p.id,
                "name": p.name,
                "beneficiary": p.beneficiary,
                "min_points": p.min_points,
                "active": p.active,
            }
            for p in programs
        ]
    )


@api_v1_bp.route("/donations", methods=["POST"])
@api_role_required(ROLE_PENYETOR)
def api_create_donation():
    payload = _json_body()
    try:
        program_id = int(payload.get("program_id"))
        points = int(payload.get("points"))
    except (TypeError, ValueError):
        return _err("program_id dan points wajib berupa angka bulat.")
    try:
        donation = donate_points(g.current_user, program_id, points)
        return _ok({"id": donation.id, "points": donation.points, "program_id": donation.program_id}, 201)
    except BusinessRuleError as exc:
        return _err(str(exc), 400)


# ---------------------------------------------------------------------------
# 13.4 Pengepul
# ---------------------------------------------------------------------------


@api_v1_bp.route("/collector/requests", methods=["GET"])
@api_role_required(ROLE_PENGEPUL)
def api_collector_requests():
    items = (
        PickupRequest.query.filter(
            (PickupRequest.collector_id == g.current_user.id)
            | ((PickupRequest.collector_id.is_(None)) & (PickupRequest.status == PICKUP_STATUS_WAITING))
        )
        .order_by(PickupRequest.created_at.desc())
        .all()
    )
    return _ok(
        [
            {
                "id": p.id,
                "code": p.request_code,
                "material": p.material,
                "estimated_weight_kg": float(p.estimated_weight),
                "address": p.address,
                "status": p.status,
            }
            for p in items
        ]
    )


@api_v1_bp.route("/collector/requests/<int:pickup_id>", methods=["PATCH"])
@api_role_required(ROLE_PENGEPUL)
def api_collector_update_request(pickup_id: int):
    pickup = db.session.get(PickupRequest, pickup_id)
    if pickup is None:
        return _err("Permintaan tidak ditemukan.", 404)

    payload = _json_body()
    action = (payload.get("action") or "").strip()
    try:
        if action in ("accept", "reject"):
            updated = respond_pickup_request(pickup, g.current_user, action=action, note=payload.get("note", ""))
            return _ok({"id": updated.id, "status": updated.status})
        if action == "complete":
            actual_weight = Decimal(str(payload.get("actual_weight", "0")))
            actual_material = (payload.get("actual_material") or pickup.material).strip()
            deposit = complete_pickup_request(
                pickup=pickup,
                collector=g.current_user,
                actual_material=actual_material,
                actual_weight=actual_weight,
                item_count=int(payload.get("item_count", 1)),
            )
            return _ok(
                {
                    "pickup_status": pickup.status,
                    "deposit_code": deposit.deposit_code,
                    "points_awarded": deposit.points_awarded,
                }
            )
        return _err("Aksi harus 'accept', 'reject', atau 'complete'.")
    except (BusinessRuleError, InvalidOperation, ValueError) as exc:
        return _err(str(exc), 400)


@api_v1_bp.route("/collector/deposits", methods=["POST"])
@api_role_required(ROLE_PENGEPUL)
def api_collector_create_deposit():
    payload = _json_body()
    depositor = db.session.get(User, payload.get("depositor_id"))
    location = db.session.get(Location, payload.get("location_id")) if payload.get("location_id") else None
    if depositor is None:
        return _err("Penyetor tidak ditemukan.", 404)
    try:
        weight = Decimal(str(payload.get("actual_weight", "0")))
        deposit = create_verified_dropbox_deposit(
            depositor=depositor,
            actor=g.current_user,
            location=location,
            material=(payload.get("material") or "").strip(),
            actual_weight=weight,
            product_note=payload.get("product_note", ""),
            item_count=int(payload.get("item_count", 1)),
            verify_now=bool(payload.get("verify_now", True)),
        )
        return _ok({"id": deposit.id, "code": deposit.deposit_code, "points_awarded": deposit.points_awarded}, 201)
    except (BusinessRuleError, InvalidOperation, ValueError) as exc:
        return _err(str(exc), 400)


@api_v1_bp.route("/collector/batches", methods=["GET", "POST"])
@api_role_required(ROLE_PENGEPUL)
def api_collector_batches():
    if request.method == "GET":
        items = ProcessingBatch.query.filter_by(collector_id=g.current_user.id).order_by(ProcessingBatch.created_at.desc()).all()
        return _ok(
            [
                {
                    "id": b.id,
                    "batch_code": b.batch_code,
                    "material": b.material,
                    "weight_kg": float(b.weight),
                    "stage": b.stage,
                    "progress_percent": b.progress_percent,
                }
                for b in items
            ]
        )

    payload = _json_body()
    try:
        weight = Decimal(str(payload.get("weight", "0")))
        batch = create_processing_batch(g.current_user, (payload.get("material") or "").strip(), weight)
        return _ok({"id": batch.id, "batch_code": batch.batch_code, "stage": batch.stage}, 201)
    except (BusinessRuleError, InvalidOperation, ValueError) as exc:
        return _err(str(exc), 400)


@api_v1_bp.route("/collector/batches/<int:batch_id>/stage", methods=["PATCH"])
@api_role_required(ROLE_PENGEPUL)
def api_collector_advance_batch(batch_id: int):
    batch = db.session.get(ProcessingBatch, batch_id)
    if batch is None:
        return _err("Batch tidak ditemukan.", 404)
    target = (_json_body().get("stage") or "").strip() or None
    try:
        updated = advance_batch_stage(batch, g.current_user, target_stage=target)
        return _ok({"id": updated.id, "stage": updated.stage, "progress_percent": updated.progress_percent})
    except BusinessRuleError as exc:
        return _err(str(exc), 400)


@api_v1_bp.route("/collector/stock", methods=["GET"])
@api_role_required(ROLE_PENGEPUL)
def api_collector_stock():
    stocks = ReadyStock.query.filter_by(collector_id=g.current_user.id).order_by(ReadyStock.created_at.desc()).all()
    return _ok(
        [
            {"id": s.id, "material": s.material, "weight_kg": float(s.weight), "status": s.status, "batch_id": s.batch_id}
            for s in stocks
        ]
    )


@api_v1_bp.route("/collector/profile", methods=["GET", "PATCH"])
@api_role_required(ROLE_PENGEPUL)
def api_collector_profile():
    profile = g.current_user.collector_profile
    if profile is None:
        return _err("Profil pengepul belum tersedia.", 404)
    if request.method == "PATCH":
        payload = _json_body()
        for field in ("business_name", "pic_name", "phone", "warehouse_address", "operating_area"):
            if field in payload and str(payload[field]).strip():
                setattr(profile, field, str(payload[field]).strip())
        db.session.commit()
    return _ok(
        {
            "business_name": profile.business_name,
            "pic_name": profile.pic_name,
            "phone": profile.phone,
            "warehouse_address": profile.warehouse_address,
            "operating_area": profile.operating_area,
            "materials": profile.accepted_materials,
        }
    )


# ---------------------------------------------------------------------------
# 13.5 Brand
# ---------------------------------------------------------------------------


@api_v1_bp.route("/brand/dashboard", methods=["GET"])
@api_role_required(ROLE_BRAND)
def api_brand_dashboard():
    from beautybank.blueprints.brand import _compute_brand_metrics, _ensure_brand_profile

    profile = _ensure_brand_profile(g.current_user)
    metrics = _compute_brand_metrics(profile)
    return _ok(
        {
            "brand_name": profile.brand_name,
            "total_items": metrics["total_items"],
            "total_weight_kg": float(metrics["total_weight"]),
            "vouchers_redeemed": metrics["vouchers_redeemed"],
            "active_depositors": metrics["active_depositors"],
        }
    )


@api_v1_bp.route("/brand/rewards", methods=["GET", "POST"])
@api_role_required(ROLE_BRAND)
def api_brand_rewards():
    from beautybank.blueprints.brand import _ensure_brand_profile

    profile = _ensure_brand_profile(g.current_user)
    if request.method == "GET":
        items = Reward.query.filter_by(brand_id=profile.id).order_by(Reward.created_at.desc()).all()
        return _ok(
            [{"id": r.id, "name": r.name, "point_cost": r.point_cost, "stock": r.stock, "active": r.active} for r in items]
        )

    payload = _json_body()
    name = (payload.get("name") or "").strip()
    try:
        point_cost = int(payload.get("point_cost", 0))
        stock = int(payload.get("stock", -1))
    except (TypeError, ValueError):
        return _err("point_cost dan stock harus berupa integer.")

    if not name or point_cost <= 0 or stock < 0:
        return _err("Nama wajib diisi, poin > 0, dan stok >= 0.")

    expiry_dt = None
    if payload.get("expiry_date"):
        try:
            expiry_dt = date.fromisoformat(str(payload["expiry_date"]))
        except ValueError:
            return _err("Format expiry_date tidak valid (YYYY-MM-DD).")

    reward = Reward(
        brand_id=profile.id,
        name=name,
        description=str(payload.get("description", "")).strip(),
        reward_type="Produk" if payload.get("reward_type") == "Produk" else "Voucher",
        point_cost=point_cost,
        stock=stock,
        active=True,
        expiry_date=expiry_dt,
    )
    db.session.add(reward)
    db.session.commit()
    return _ok({"id": reward.id, "name": reward.name, "point_cost": reward.point_cost, "stock": reward.stock}, 201)


@api_v1_bp.route("/brand/rewards/<int:reward_id>", methods=["PATCH"])
@api_role_required(ROLE_BRAND)
def api_brand_update_reward(reward_id: int):
    from beautybank.blueprints.brand import _ensure_brand_profile

    profile = _ensure_brand_profile(g.current_user)
    reward = Reward.query.filter_by(id=reward_id, brand_id=profile.id).first()
    if reward is None:
        return _err("Voucher tidak ditemukan.", 404)

    payload = _json_body()
    if "active" in payload:
        reward.active = bool(payload["active"])
    if "stock" in payload:
        stock = int(payload["stock"])
        if stock < 0:
            return _err("Stok tidak boleh negatif.")
        reward.stock = stock
    if "point_cost" in payload:
        cost = int(payload["point_cost"])
        if cost <= 0:
            return _err("Poin harus > 0.")
        reward.point_cost = cost
    db.session.commit()
    return _ok({"id": reward.id, "active": reward.active, "stock": reward.stock, "point_cost": reward.point_cost})


@api_v1_bp.route("/brand/redemptions", methods=["GET"])
@api_role_required(ROLE_BRAND)
def api_brand_redemptions():
    from beautybank.blueprints.brand import _compute_brand_metrics, _ensure_brand_profile

    profile = _ensure_brand_profile(g.current_user)
    metrics = _compute_brand_metrics(profile)
    return _ok(
        [
            {
                "id": r.id,
                "voucher_code": r.voucher_code,
                "reward_name": r.reward.name,
                "user_name": r.user.name,
                "status": r.status,
                "redeemed_at": r.redeemed_at.isoformat(),
            }
            for r in metrics["redemptions"]
        ]
    )


@api_v1_bp.route("/brand/redemptions/<int:redemption_id>/use", methods=["PATCH"])
@api_role_required(ROLE_BRAND)
def api_brand_use_redemption(redemption_id: int):
    try:
        redemption = mark_voucher_used(redemption_id, g.current_user)
        return _ok({"id": redemption.id, "status": redemption.status})
    except BusinessRuleError as exc:
        return _err(str(exc), 400)


@api_v1_bp.route("/brand/statistics", methods=["GET"])
@api_role_required(ROLE_BRAND)
def api_brand_statistics():
    from beautybank.blueprints.brand import _compute_brand_metrics, _ensure_brand_profile

    profile = _ensure_brand_profile(g.current_user)
    metrics = _compute_brand_metrics(profile)
    return _ok(
        {
            "composition": [
                {"material": c["material"], "weight_kg": float(c["weight"]), "percent": c["percent"]}
                for c in metrics["composition"]
            ]
        }
    )


@api_v1_bp.route("/brand/profile", methods=["GET", "PATCH"])
@api_role_required(ROLE_BRAND)
def api_brand_profile():
    from beautybank.blueprints.brand import _ensure_brand_profile

    profile = _ensure_brand_profile(g.current_user)
    if request.method == "PATCH":
        payload = _json_body()
        for field in ("brand_name", "contact_email", "website", "program_summary"):
            if field in payload and str(payload[field]).strip():
                setattr(profile, field, str(payload[field]).strip())
        db.session.commit()
    return _ok(
        {
            "brand_name": profile.brand_name,
            "contact_email": profile.contact_email,
            "website": profile.website,
            "program_summary": profile.program_summary,
        }
    )


# ---------------------------------------------------------------------------
# 13.6 Admin
# ---------------------------------------------------------------------------


@api_v1_bp.route("/admin/dashboard", methods=["GET"])
@api_role_required(ROLE_ADMIN)
def api_admin_dashboard():
    impact = compute_platform_impact("all")
    return _ok(
        {
            "active_depositors": impact["active_depositors"],
            "total_deposits": impact["total_deposits"],
            "total_weight_kg": float(impact["total_weight"]),
            "points_redeemed": impact["points_redeemed"],
        }
    )


@api_v1_bp.route("/admin/articles", methods=["GET", "POST"])
@api_role_required(ROLE_ADMIN)
def api_admin_articles():
    if request.method == "GET":
        items = Article.query.order_by(Article.created_at.desc()).all()
        return _ok([{"id": a.id, "title": a.title, "topic": a.topic, "status": a.status} for a in items])

    payload = _json_body()
    title = (payload.get("title") or "").strip()
    content = (payload.get("content") or "").strip()
    topic = (payload.get("topic") or EDUCATION_TOPICS[0]).strip()
    status = (payload.get("status") or ARTICLE_STATUS_DRAFT).strip()
    if not title or not content:
        return _err("Judul dan isi artikel wajib diisi.")

    article = Article(
        title=title,
        topic=topic if topic in EDUCATION_TOPICS else EDUCATION_TOPICS[0],
        summary=str(payload.get("summary", "")).strip(),
        content=content,
        status=status if status in (ARTICLE_STATUS_DRAFT, ARTICLE_STATUS_PUBLISHED) else ARTICLE_STATUS_DRAFT,
        published_at=utc_now() if status == ARTICLE_STATUS_PUBLISHED else None,
        author_id=g.current_user.id,
    )
    db.session.add(article)
    db.session.commit()
    return _ok({"id": article.id, "title": article.title, "status": article.status}, 201)


@api_v1_bp.route("/admin/articles/<int:article_id>", methods=["PATCH", "DELETE"])
@api_role_required(ROLE_ADMIN)
def api_admin_article_item(article_id: int):
    article = db.session.get(Article, article_id)
    if article is None:
        return _err("Artikel tidak ditemukan.", 404)
    if request.method == "DELETE":
        db.session.delete(article)
        db.session.commit()
        return _ok({"deleted": True})

    payload = _json_body()
    if "title" in payload:
        article.title = str(payload["title"]).strip()
    if "content" in payload:
        article.content = str(payload["content"]).strip()
    if "status" in payload and payload["status"] in (ARTICLE_STATUS_DRAFT, ARTICLE_STATUS_PUBLISHED):
        if payload["status"] == ARTICLE_STATUS_PUBLISHED and article.status != ARTICLE_STATUS_PUBLISHED:
            article.published_at = utc_now()
        article.status = payload["status"]
    db.session.commit()
    return _ok({"id": article.id, "status": article.status})


@api_v1_bp.route("/admin/locations", methods=["GET", "POST"])
@api_role_required(ROLE_ADMIN)
def api_admin_locations():
    if request.method == "GET":
        return _ok([loc.to_dict() for loc in Location.query.order_by(Location.created_at.desc()).all()])

    payload = _json_body()
    name = (payload.get("name") or "").strip()
    address = (payload.get("address") or "").strip()
    if not name or not address:
        return _err("Nama dan alamat wajib diisi.")
    materials = payload.get("materials") or list(SUPPORTED_MATERIALS)
    loc = Location(
        name=name,
        address=address,
        lat=payload.get("lat"),
        lng=payload.get("lng"),
        accepted_materials_csv=",".join([m for m in materials if m in SUPPORTED_MATERIALS]),
        closing_time=str(payload.get("closing_time", "16.00")),
        opening_hours=str(payload.get("opening_hours", "08.00 - 16.00")),
        status=LOCATION_STATUS_ACTIVE,
    )
    db.session.add(loc)
    db.session.commit()
    return _ok(loc.to_dict(), 201)


@api_v1_bp.route("/admin/locations/<int:location_id>", methods=["PATCH", "DELETE"])
@api_role_required(ROLE_ADMIN)
def api_admin_location_item(location_id: int):
    loc = db.session.get(Location, location_id)
    if loc is None:
        return _err("Lokasi tidak ditemukan.", 404)
    if request.method == "DELETE":
        db.session.delete(loc)
        db.session.commit()
        return _ok({"deleted": True})
    payload = _json_body()
    if "status" in payload and payload["status"] in (LOCATION_STATUS_ACTIVE, LOCATION_STATUS_INACTIVE):
        loc.status = payload["status"]
    db.session.commit()
    return _ok(loc.to_dict())


@api_v1_bp.route("/admin/point-rates", methods=["GET", "PATCH"])
@api_role_required(ROLE_ADMIN)
def api_admin_point_rates():
    ensure_default_point_rates()
    if request.method == "PATCH":
        payload = _json_body()
        before = get_all_point_rates()
        for material, val in payload.items():
            if material in SUPPORTED_MATERIALS:
                int_val = int(val)
                if int_val <= 0:
                    return _err(f"Tarif {material} harus > 0.")
                row = PointRate.query.filter_by(material=material).first()
                row.points_per_kg = int_val
                row.updated_by = g.current_user.id
        after = get_all_point_rates()
        log_audit(g.current_user.id, "update_point_rates_api", "PointRate", "all", before=before, after=after)
        db.session.commit()
    return _ok(get_all_point_rates())


@api_v1_bp.route("/admin/partner-applications", methods=["GET"])
@api_role_required(ROLE_ADMIN)
def api_admin_partner_applications():
    items = PartnerApplication.query.order_by(PartnerApplication.created_at.desc()).all()
    return _ok(
        [
            {
                "id": a.id,
                "partner_type": a.partner_type,
                "business_name": a.business_name,
                "pic_name": a.pic_name,
                "status": a.status,
                "materials": a.materials_list,
            }
            for a in items
        ]
    )


@api_v1_bp.route("/admin/partner-applications/<int:app_id>", methods=["PATCH"])
@api_role_required(ROLE_ADMIN)
def api_admin_decide_partner(app_id: int):
    application = db.session.get(PartnerApplication, app_id)
    if application is None:
        return _err("Pengajuan mitra tidak ditemukan.", 404)
    if application.status != PARTNER_STATUS_PENDING:
        return _err("Pengajuan sudah diputuskan sebelumnya.", 409)

    decision = (_json_body().get("decision") or "").strip()
    if decision == "approve":
        application.status = PARTNER_STATUS_APPROVED
        application.user.status = "active"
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
    elif decision == "reject":
        application.status = PARTNER_STATUS_REJECTED
        application.user.status = "rejected"
    else:
        return _err("decision harus 'approve' atau 'reject'.")

    application.reviewed_by = g.current_user.id
    application.reviewed_at = utc_now()
    log_audit(g.current_user.id, f"partner_{decision}_api", "PartnerApplication", application.id)
    db.session.commit()
    return _ok({"id": application.id, "status": application.status})


@api_v1_bp.route("/admin/reports", methods=["GET"])
@api_role_required(ROLE_ADMIN)
def api_admin_reports():
    period = (request.args.get("periode") or "month").strip()
    impact = compute_platform_impact(period)
    return _ok(
        {
            "period": period,
            "total_weight_kg": float(impact["total_weight"]),
            "total_points_issued": impact["total_points_issued"],
            "rows": [
                {"material": c["material"], "weight_kg": float(c["weight"]), "points": c["points"]}
                for c in impact["composition"]
            ],
        }
    )


@api_v1_bp.route("/admin/reports/export", methods=["GET"])
@api_role_required(ROLE_ADMIN)
def api_admin_reports_export():
    period = (request.args.get("periode") or "month").strip()
    impact = compute_platform_impact(period)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Material", "Berat (kg)", "Poin Keluar"])
    for c in impact["composition"]:
        writer.writerow([c["material"], f"{c['weight']:.2f}", c["points"]])
    return Response(
        buf.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename=laporan-{period}.csv"},
    )
