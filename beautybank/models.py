"""Model database SQLAlchemy untuk Beauty Bank (PRD Bagian 12).

Catatan integritas data:
- Berat disimpan memakai Numeric(10, 2) -> Python Decimal (bukan float).
- Tarif poin & biaya poin disimpan sebagai Integer.
- PointLedger adalah sumber utama pencatatan transaksi poin.
- Foreign key diaktifkan pada SQLite melalui extensions.py.
"""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal

from werkzeug.security import check_password_hash, generate_password_hash

from beautybank.constants import (
    ARTICLE_STATUS_DRAFT,
    BATCH_STAGES,
    DEPOSIT_STATUS_SUBMITTED,
    LOCATION_STATUS_ACTIVE,
    PARTNER_STATUS_PENDING,
    PICKUP_STATUS_WAITING,
    VOUCHER_STATUS_UNUSED,
)
from beautybank.extensions import db


def utc_now() -> datetime:
    """Kembalikan waktu UTC saat ini (naive UTC agar konsisten dengan SQLite)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


# ---------------------------------------------------------------------------
# 1. Autentikasi, Pengguna, dan Profil Mitra
# ---------------------------------------------------------------------------


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(160), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(30), default="")
    address = db.Column(db.Text, default="")
    role = db.Column(db.String(20), nullable=False, index=True)  # penyetor|pengepul|brand|admin
    status = db.Column(db.String(20), nullable=False, default="active")  # active|pending|rejected|inactive
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    partner_application = db.relationship(
        "PartnerApplication",
        back_populates="user",
        uselist=False,
        foreign_keys="PartnerApplication.user_id",
    )
    collector_profile = db.relationship("CollectorProfile", back_populates="user", uselist=False)
    brand_profile = db.relationship("BrandProfile", back_populates="user", uselist=False)

    def set_password(self, raw_password: str) -> None:
        self.password_hash = generate_password_hash(raw_password, method="pbkdf2:sha256")

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)

    def to_public_dict(self) -> dict:
        return {
            "id": self.id,
            "nama": self.name,
            "email": self.email,
            "phone": self.phone or "",
            "address": self.address or "",
            "role": self.role,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class PasswordResetToken(db.Model):
    __tablename__ = "password_reset_tokens"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    token = db.Column(db.String(128), unique=True, nullable=False, index=True)
    expires_at = db.Column(db.DateTime, nullable=False)
    used_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    user = db.relationship("User")

    @property
    def is_valid(self) -> bool:
        return self.used_at is None and self.expires_at > utc_now()


class PartnerApplication(db.Model):
    __tablename__ = "partner_applications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)
    partner_type = db.Column(db.String(20), nullable=False)  # pengepul | brand
    business_name = db.Column(db.String(160), nullable=False)
    pic_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(160), nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    address = db.Column(db.Text, nullable=False)
    operating_area = db.Column(db.String(160), default="")
    materials_csv = db.Column(db.String(160), default="PET,HDPE,PP,Kaca,Aluminium")
    website = db.Column(db.String(200), default="")
    nib_file_path = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(20), nullable=False, default=PARTNER_STATUS_PENDING)
    review_note = db.Column(db.Text, default="")
    reviewed_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    reviewed_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    user = db.relationship("User", back_populates="partner_application", foreign_keys=[user_id])
    reviewer = db.relationship("User", foreign_keys=[reviewed_by])

    @property
    def materials_list(self) -> list[str]:
        return [m.strip() for m in (self.materials_csv or "").split(",") if m.strip()]


class CollectorProfile(db.Model):
    __tablename__ = "collector_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)
    business_name = db.Column(db.String(160), nullable=False)
    pic_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30), default="")
    warehouse_address = db.Column(db.Text, default="")
    operating_area = db.Column(db.String(160), default="")
    accepted_materials_csv = db.Column(db.String(160), default="PET,HDPE,PP,Kaca,Aluminium")
    description = db.Column(db.Text, default="")

    user = db.relationship("User", back_populates="collector_profile")

    @property
    def accepted_materials(self) -> list[str]:
        return [m.strip() for m in (self.accepted_materials_csv or "").split(",") if m.strip()]


class BrandProfile(db.Model):
    __tablename__ = "brand_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)
    brand_name = db.Column(db.String(160), nullable=False)
    category = db.Column(db.String(60), default="Skincare")
    program_summary = db.Column(db.String(200), default="Program take-back kemasan kosmetik")
    program_detail = db.Column(db.Text, default="")
    contact_email = db.Column(db.String(160), default="")
    website = db.Column(db.String(200), default="")
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    user = db.relationship("User", back_populates="brand_profile")
    rewards = db.relationship("Reward", back_populates="brand")


# ---------------------------------------------------------------------------
# 2. Katalog Produk, Scan Foto, dan Lokasi
# ---------------------------------------------------------------------------


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False, index=True)
    brand_name = db.Column(db.String(120), nullable=False, index=True)
    category = db.Column(db.String(40), nullable=False, index=True)  # Skincare|Makeup|Rambut|Tubuh
    material = db.Column(db.String(120), nullable=False)
    recycle_status = db.Column(db.String(30), nullable=False)  # Bisa|Dengan syarat|Belum diterima
    preparation_instructions = db.Column(db.Text, default="")
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "nama": self.name,
            "produsen": self.brand_name,
            "kategori": self.category,
            "material": self.material,
            "status_daur_ulang": self.recycle_status,
            "instruksi": self.preparation_instructions or "",
        }


class ScanRecord(db.Model):
    __tablename__ = "scan_records"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    image_path = db.Column(db.String(255), nullable=False)
    predicted_product = db.Column(db.String(160), nullable=False)
    predicted_material = db.Column(db.String(120), nullable=False)
    predicted_status = db.Column(db.String(30), nullable=False)
    confidence = db.Column(db.Integer, nullable=False, default=0)  # 0-100
    instructions = db.Column(db.Text, default="")
    is_confident = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    user = db.relationship("User")


class Location(db.Model):
    __tablename__ = "locations"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False)
    address = db.Column(db.Text, nullable=False)
    lat = db.Column(db.Float, nullable=True)
    lng = db.Column(db.Float, nullable=True)
    accepted_materials_csv = db.Column(db.String(160), nullable=False, default="PET,HDPE")
    opening_hours = db.Column(db.String(80), default="08.00 - 16.00")
    closing_time = db.Column(db.String(20), default="16.00")
    status = db.Column(db.String(20), nullable=False, default=LOCATION_STATUS_ACTIVE)  # Aktif|Nonaktif
    location_type = db.Column(db.String(30), nullable=False, default="Drop-box")  # Drop-box|Pengepul
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    @property
    def accepted_materials(self) -> list[str]:
        return [m.strip() for m in (self.accepted_materials_csv or "").split(",") if m.strip()]

    @property
    def has_coordinates(self) -> bool:
        return self.lat is not None and self.lng is not None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "nama": self.name,
            "alamat": self.address,
            "lat": self.lat,
            "lng": self.lng,
            "material_diterima": self.accepted_materials,
            "jam_operasional": self.opening_hours or "Tidak tersedia",
            "jam_tutup": self.closing_time or "Tidak tersedia",
            "status": self.status,
            "tipe": self.location_type,
        }


# ---------------------------------------------------------------------------
# 3. Permintaan Jemput, Setoran, dan Timeline
# ---------------------------------------------------------------------------


class PickupRequest(db.Model):
    __tablename__ = "pickup_requests"

    id = db.Column(db.Integer, primary_key=True)
    request_code = db.Column(db.String(30), unique=True, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    collector_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)
    material = db.Column(db.String(40), nullable=False)
    estimated_weight = db.Column(db.Numeric(10, 2), nullable=False)
    actual_weight = db.Column(db.Numeric(10, 2), nullable=True)
    actual_material = db.Column(db.String(40), nullable=True)
    address = db.Column(db.Text, nullable=False)
    requested_at = db.Column(db.DateTime, nullable=False)
    note = db.Column(db.Text, default="")
    image_path = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(20), nullable=False, default=PICKUP_STATUS_WAITING, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    updated_at = db.Column(db.DateTime, nullable=False, default=utc_now, onupdate=utc_now)

    user = db.relationship("User", foreign_keys=[user_id])
    collector = db.relationship("User", foreign_keys=[collector_id])
    deposit = db.relationship("Deposit", back_populates="pickup_request", uselist=False)
    history = db.relationship(
        "DepositStatusHistory",
        back_populates="pickup_request",
        order_by="DepositStatusHistory.timestamp.asc()",
    )


class Deposit(db.Model):
    __tablename__ = "deposits"

    id = db.Column(db.Integer, primary_key=True)
    deposit_code = db.Column(db.String(30), unique=True, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    collector_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)
    location_id = db.Column(db.Integer, db.ForeignKey("locations.id"), nullable=True)
    pickup_request_id = db.Column(db.Integer, db.ForeignKey("pickup_requests.id"), nullable=True, unique=True)
    source = db.Column(db.String(20), nullable=False, default="drop_box")  # drop_box | jemput
    product_note = db.Column(db.String(160), default="")
    material = db.Column(db.String(40), nullable=False, index=True)
    actual_weight = db.Column(db.Numeric(10, 2), nullable=False)
    item_count = db.Column(db.Integer, nullable=False, default=1)
    verified_status = db.Column(db.String(20), nullable=False, default=DEPOSIT_STATUS_SUBMITTED, index=True)
    points_awarded = db.Column(db.Integer, nullable=False, default=0)
    rate_snapshot = db.Column(db.Integer, nullable=False, default=0)
    points_credited = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    verified_at = db.Column(db.DateTime, nullable=True)

    user = db.relationship("User", foreign_keys=[user_id])
    collector = db.relationship("User", foreign_keys=[collector_id])
    location = db.relationship("Location")
    pickup_request = db.relationship("PickupRequest", back_populates="deposit")
    history = db.relationship(
        "DepositStatusHistory",
        back_populates="deposit",
        order_by="DepositStatusHistory.timestamp.asc()",
    )


class DepositStatusHistory(db.Model):
    __tablename__ = "deposit_status_history"

    id = db.Column(db.Integer, primary_key=True)
    deposit_id = db.Column(db.Integer, db.ForeignKey("deposits.id"), nullable=True, index=True)
    pickup_request_id = db.Column(db.Integer, db.ForeignKey("pickup_requests.id"), nullable=True, index=True)
    status = db.Column(db.String(30), nullable=False)
    actor_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    timestamp = db.Column(db.DateTime, nullable=False, default=utc_now)
    note = db.Column(db.Text, default="")

    deposit = db.relationship("Deposit", back_populates="history")
    pickup_request = db.relationship("PickupRequest", back_populates="history")
    actor = db.relationship("User")


# ---------------------------------------------------------------------------
# 4. Poin, Hadiah, Penukaran, dan Donasi
# ---------------------------------------------------------------------------


class PointRate(db.Model):
    __tablename__ = "point_rates"

    id = db.Column(db.Integer, primary_key=True)
    material = db.Column(db.String(40), unique=True, nullable=False)
    points_per_kg = db.Column(db.Integer, nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False, default=utc_now, onupdate=utc_now)
    updated_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)


class PointLedger(db.Model):
    __tablename__ = "point_ledger"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    transaction_type = db.Column(db.String(30), nullable=False)  # deposit_credit|redemption_debit|donation_debit
    reference_id = db.Column(db.String(60), nullable=False)
    description = db.Column(db.String(220), nullable=False)
    credit = db.Column(db.Integer, nullable=False, default=0)
    debit = db.Column(db.Integer, nullable=False, default=0)
    balance_snapshot = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    user = db.relationship("User")


class Reward(db.Model):
    __tablename__ = "rewards"

    id = db.Column(db.Integer, primary_key=True)
    brand_id = db.Column(db.Integer, db.ForeignKey("brand_profiles.id"), nullable=True, index=True)
    name = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, default="")
    reward_type = db.Column(db.String(20), nullable=False, default="Voucher")  # Voucher | Produk
    point_cost = db.Column(db.Integer, nullable=False)
    stock = db.Column(db.Integer, nullable=False, default=0)
    active = db.Column(db.Boolean, nullable=False, default=True)
    terms = db.Column(db.Text, default="")
    expiry_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    brand = db.relationship("BrandProfile", back_populates="rewards")

    @property
    def partner_label(self) -> str:
        return self.brand.brand_name if self.brand else "Beauty Bank"


class Redemption(db.Model):
    __tablename__ = "redemptions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    reward_id = db.Column(db.Integer, db.ForeignKey("rewards.id"), nullable=False, index=True)
    point_cost = db.Column(db.Integer, nullable=False)
    voucher_code = db.Column(db.String(40), unique=True, nullable=False, index=True)
    status = db.Column(db.String(25), nullable=False, default=VOUCHER_STATUS_UNUSED)
    redeemed_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    expiry_date = db.Column(db.Date, nullable=True)

    user = db.relationship("User")
    reward = db.relationship("Reward")
    usage = db.relationship("VoucherUsage", back_populates="redemption", uselist=False)


class VoucherUsage(db.Model):
    __tablename__ = "voucher_usages"

    id = db.Column(db.Integer, primary_key=True)
    redemption_id = db.Column(db.Integer, db.ForeignKey("redemptions.id"), nullable=False, unique=True)
    brand_id = db.Column(db.Integer, db.ForeignKey("brand_profiles.id"), nullable=False)
    used_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    used_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    redemption = db.relationship("Redemption", back_populates="usage")
    brand = db.relationship("BrandProfile")
    actor = db.relationship("User")


class DonationProgram(db.Model):
    __tablename__ = "donation_programs"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, default="")
    beneficiary = db.Column(db.String(160), nullable=False)
    min_points = db.Column(db.Integer, nullable=False, default=50)
    active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)


class Donation(db.Model):
    __tablename__ = "donations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    program_id = db.Column(db.Integer, db.ForeignKey("donation_programs.id"), nullable=False, index=True)
    points = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    user = db.relationship("User")
    program = db.relationship("DonationProgram")


# ---------------------------------------------------------------------------
# 5. Edukasi, Pengolahan Pengepul, dan Audit Log
# ---------------------------------------------------------------------------


class Article(db.Model):
    __tablename__ = "articles"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    topic = db.Column(db.String(40), nullable=False, index=True)  # Pemilahan|Daur ulang|Poin
    summary = db.Column(db.Text, default="")
    content = db.Column(db.Text, nullable=False)
    read_minutes = db.Column(db.Integer, nullable=False, default=3)
    image_path = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(20), nullable=False, default=ARTICLE_STATUS_DRAFT, index=True)
    published_at = db.Column(db.DateTime, nullable=True)
    author_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    updated_at = db.Column(db.DateTime, nullable=False, default=utc_now, onupdate=utc_now)

    author = db.relationship("User")


class ProcessingBatch(db.Model):
    __tablename__ = "processing_batches"

    id = db.Column(db.Integer, primary_key=True)
    collector_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    batch_code = db.Column(db.String(30), unique=True, nullable=False)
    material = db.Column(db.String(40), nullable=False)
    weight = db.Column(db.Numeric(10, 2), nullable=False)
    stage = db.Column(db.String(30), nullable=False, default=BATCH_STAGES[0])
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    updated_at = db.Column(db.DateTime, nullable=False, default=utc_now, onupdate=utc_now)

    collector = db.relationship("User")
    ready_stock = db.relationship("ReadyStock", back_populates="batch", uselist=False)

    @property
    def stage_index(self) -> int:
        return BATCH_STAGES.index(self.stage) if self.stage in BATCH_STAGES else 0

    @property
    def next_stage(self) -> str | None:
        idx = self.stage_index
        if idx + 1 < len(BATCH_STAGES):
            return BATCH_STAGES[idx + 1]
        return None

    @property
    def progress_percent(self) -> int:
        return int(((self.stage_index + 1) / len(BATCH_STAGES)) * 100)


class ReadyStock(db.Model):
    __tablename__ = "ready_stocks"

    id = db.Column(db.Integer, primary_key=True)
    collector_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    material = db.Column(db.String(40), nullable=False)
    weight = db.Column(db.Numeric(10, 2), nullable=False)
    batch_id = db.Column(db.Integer, db.ForeignKey("processing_batches.id"), nullable=False, unique=True)
    status = db.Column(db.String(30), nullable=False, default="Siap jual")
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    collector = db.relationship("User")
    batch = db.relationship("ProcessingBatch", back_populates="ready_stock")


class AuditLog(db.Model):
    __tablename__ = "audit_logs"

    id = db.Column(db.Integer, primary_key=True)
    actor_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    action = db.Column(db.String(80), nullable=False)
    entity = db.Column(db.String(80), nullable=False)
    entity_id = db.Column(db.String(60), nullable=False)
    before_json = db.Column(db.Text, default="")
    after_json = db.Column(db.Text, default="")
    timestamp = db.Column(db.DateTime, nullable=False, default=utc_now)

    actor = db.relationship("User")
