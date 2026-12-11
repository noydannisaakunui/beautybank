"""Konstanta dan aturan bisnis Beauty Bank sesuai PRD Bagian 8 & 9.

Semua nilai enum, tarif awal, dan tahapan proses dikumpulkan di satu file ini
agar mudah ditemukan dan diubah saat aturan bisnis diperbarui.
"""

from __future__ import annotations

from decimal import Decimal
from zoneinfo import ZoneInfo

# Zona waktu layanan (PRD Bagian 11)
JAKARTA_TZ = ZoneInfo("Asia/Jakarta")

# Role pengguna
ROLE_PENYETOR = "penyetor"
ROLE_PENGEPUL = "pengepul"
ROLE_BRAND = "brand"
ROLE_ADMIN = "admin"
ALL_ROLES = (ROLE_PENYETOR, ROLE_PENGEPUL, ROLE_BRAND, ROLE_ADMIN)

# BR-01: Material yang didukung
SUPPORTED_MATERIALS = ("PET", "HDPE", "PP", "Kaca", "Aluminium")

# BR-04: Tarif awal poin per kg
DEFAULT_POINT_RATES = {
    "PET": 10,
    "HDPE": 12,
    "PP": 8,
    "Kaca": 6,
    "Aluminium": 20,
}

# BR-02: Berat minimum permintaan penjemputan (kg)
MIN_PICKUP_WEIGHT_KG = Decimal("2.00")

# BR-07: Level pengguna berdasarkan total poin lifetime
LEVEL_THRESHOLDS = [
    {"level": 1, "name": "Level 1", "badge": "Pemula Hijau", "min_points": 0, "max_points": 499},
    {"level": 2, "name": "Level 2", "badge": "Sahabat Kemasan", "min_points": 500, "max_points": 1499},
    {"level": 3, "name": "Level 3", "badge": "Penjaga Daur Ulang", "min_points": 1500, "max_points": 3999},
    {"level": 4, "name": "Level 4", "badge": "Duta Beauty Bank", "min_points": 4000, "max_points": None},
]

# Kategori Indeks Produk (FR-03)
PRODUCT_CATEGORIES = ("Skincare", "Makeup", "Rambut", "Tubuh")

# Status daur ulang Indeks Produk (FR-03)
RECYCLE_STATUSES = ("Bisa", "Dengan syarat", "Belum diterima")

# Topik Edukasi (FR-12)
EDUCATION_TOPICS = ("Pemilahan", "Daur ulang", "Poin")

# Kategori Katalog Hadiah (FR-09)
REWARD_TYPES = ("Voucher", "Produk")

# BR-18: Urutan tahapan batch pengolahan Pengepul
BATCH_STAGES = ("Diterima", "Pencucian", "Pencacahan", "Pelletizing", "Siap jual")

# Status pengajuan mitra (Bagian 9.1)
PARTNER_STATUS_PENDING = "Diajukan"
PARTNER_STATUS_APPROVED = "Disetujui"
PARTNER_STATUS_REJECTED = "Ditolak"

# Status permintaan jemput (Bagian 9.2)
PICKUP_STATUS_WAITING = "Menunggu"
PICKUP_STATUS_SCHEDULED = "Dijadwalkan"
PICKUP_STATUS_COMPLETED = "Selesai"
PICKUP_STATUS_REJECTED = "Ditolak"

# Status setoran & timeline (Bagian 9.3)
DEPOSIT_TIMELINE_STEPS = ("Diajukan", "Diterima", "Perjalanan", "Timbang", "Selesai")
DEPOSIT_STATUS_SUBMITTED = "Diajukan"
DEPOSIT_STATUS_RECEIVED = "Diterima"
DEPOSIT_STATUS_ON_THE_WAY = "Perjalanan"
DEPOSIT_STATUS_WEIGHING = "Timbang"
DEPOSIT_STATUS_COMPLETED = "Selesai"
DEPOSIT_STATUS_REJECTED = "Ditolak"

# Status voucher pengguna (Bagian 9.5)
VOUCHER_STATUS_UNUSED = "Belum digunakan"
VOUCHER_STATUS_USED = "Digunakan"
VOUCHER_STATUS_EXPIRED = "Kedaluwarsa"

# Status artikel & lokasi (Bagian 9.6 & 9.7)
ARTICLE_STATUS_DRAFT = "Draft"
ARTICLE_STATUS_PUBLISHED = "Published"
LOCATION_STATUS_ACTIVE = "Aktif"
LOCATION_STATUS_INACTIVE = "Nonaktif"

# BR-13 & BR-14: Keamanan autentikasi
RESET_TOKEN_EXPIRY_MINUTES = 15
MIN_PASSWORD_LENGTH = 8

# Ekstensi file yang diizinkan untuk upload
ALLOWED_IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
ALLOWED_NIB_EXTENSIONS = {"pdf", "jpg", "jpeg", "png"}
MAX_IMAGE_BYTES = 4 * 1024 * 1024  # 4 MB
MAX_NIB_BYTES = 4 * 1024 * 1024    # 4 MB
