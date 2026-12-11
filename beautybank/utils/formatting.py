"""Filter format tampilan Bahasa Indonesia dan zona waktu Asia/Jakarta."""

from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal

from beautybank.constants import JAKARTA_TZ

BULAN_ID = [
    "",
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "Mei",
    "Jun",
    "Jul",
    "Agu",
    "Sep",
    "Okt",
    "Nov",
    "Des",
]


def to_jakarta_dt(dt: datetime | None) -> datetime | None:
    """Konversi naive UTC datetime ke timezone Asia/Jakarta."""
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(JAKARTA_TZ)


def format_date_id(value: datetime | date | None) -> str:
    """Format tanggal menjadi contoh: '28 Okt 2026'."""
    if value is None:
        return "—"
    if isinstance(value, datetime):
        value = to_jakarta_dt(value)
    return f"{value.day} {BULAN_ID[value.month]} {value.year}"


def format_datetime_id(value: datetime | None) -> str:
    """Format tanggal & jam WIB menjadi contoh: '28 Okt 2026, 14:30 WIB'."""
    if value is None:
        return "—"
    dt = to_jakarta_dt(value)
    return f"{dt.day} {BULAN_ID[dt.month]} {dt.year}, {dt.strftime('%H:%M')} WIB"


def format_number_id(value: int | float | Decimal | None) -> str:
    """Format angka ribuan memakai titik (standar Indonesia): 1240 -> '1.240'."""
    if value is None:
        return "0"
    if isinstance(value, (int,)):
        return f"{value:,}".replace(",", ".")
    val = float(value)
    if val.is_integer():
        return f"{int(val):,}".replace(",", ".")
    formatted = f"{val:,.2f}".rstrip("0").rstrip(".")
    return formatted.replace(",", "_").replace(".", ",").replace("_", ".")


def format_weight_id(value: Decimal | float | int | None) -> str:
    """Format berat dalam kg dengan koma desimal: 2.40 -> '2,4 kg'."""
    if value is None:
        return "0 kg"
    dec = Decimal(str(value))
    text = f"{dec:.2f}".rstrip("0").rstrip(".")
    return f"{text.replace('.', ',')} kg"


def status_badge_class(status: str) -> str:
    """Map teks status ke kelas warna semantik (PRD 21.2.5)."""
    s = (status or "").strip().lower()
    if s in ("bisa", "aktif", "published", "selesai", "terverifikasi", "disetujui", "siap jual", "buka", "digunakan"):
        return "badge-success"
    if s in ("dengan syarat", "menunggu", "diajukan", "diterima", "dijadwalkan", "perjalanan", "timbang", "draft", "belum digunakan", "pencucian", "pencacahan", "pelletizing"):
        return "badge-warning"
    if s in ("belum diterima", "ditolak", "habis", "nonaktif", "kedaluwarsa"):
        return "badge-danger"
    return "badge-info"
