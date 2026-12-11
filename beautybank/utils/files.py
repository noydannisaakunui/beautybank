"""Validasi dan penyimpanan aman file upload (NIB dan foto kemasan).

Aturan keamanan (PRD 10.4):
- Validasi ekstensi dan header biner (magic bytes) agar file berbahaya ditolak.
- Batasi ukuran file maksimal.
- Simpan di luar folder `static/` dengan nama UUID internal tanpa input user.
"""

from __future__ import annotations

import uuid
from pathlib import Path

from flask import current_app
from werkzeug.datastructures import FileStorage

from beautybank.constants import (
    ALLOWED_IMAGE_EXTENSIONS,
    ALLOWED_NIB_EXTENSIONS,
    MAX_IMAGE_BYTES,
    MAX_NIB_BYTES,
)


class FileUploadError(ValueError):
    """Error validasi file upload yang ramah pengguna."""


def _detect_magic_type(header: bytes) -> str | None:
    """Deteksi tipe file dasar dari magic bytes awal."""
    if header.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if header.startswith(b"RIFF") and b"WEBP" in header[:16]:
        return "webp"
    if header.startswith(b"%PDF"):
        return "pdf"
    return None


def _save_validated_file(
    file_storage: FileStorage | None,
    category: str,
    allowed_exts: set[str],
    max_bytes: int,
    label: str,
) -> str:
    """Validasi lalu simpan file ke `instance/uploads/<category>/<uuid>.<ext>`."""
    if file_storage is None or not file_storage.filename:
        raise FileUploadError(f"{label} wajib diunggah.")

    filename = file_storage.filename.strip()
    if "." not in filename:
        raise FileUploadError(f"Format {label} tidak didukung.")

    ext = filename.rsplit(".", 1)[1].lower()
    if ext not in allowed_exts:
        allowed_str = ", ".join(sorted(ext.upper() for ext in allowed_exts))
        raise FileUploadError(f"Format {label} tidak didukung. Gunakan file: {allowed_str}.")

    data = file_storage.read()
    file_storage.seek(0)
    if not data:
        raise FileUploadError(f"File {label} kosong.")
    if len(data) > max_bytes:
        max_mb = max_bytes // (1024 * 1024)
        raise FileUploadError(f"Ukuran {label} melebihi batas maksimal {max_mb} MB.")

    detected = _detect_magic_type(data[:16])
    valid_map = {
        "jpg": {"jpg", "jpeg"},
        "png": {"png"},
        "webp": {"webp"},
        "pdf": {"pdf"},
    }
    if detected is None or ext not in valid_map.get(detected, set()):
        allowed_str = ", ".join(sorted(ext.upper() for ext in allowed_exts))
        raise FileUploadError(f"Isi file {label} tidak valid atau rusak. Gunakan file asli ({allowed_str}).")

    upload_root = Path(current_app.config["UPLOAD_ROOT"])
    target_dir = upload_root / category
    target_dir.mkdir(parents=True, exist_ok=True)

    internal_name = f"{uuid.uuid4().hex}.{ext}"
    target_path = target_dir / internal_name
    target_path.write_bytes(data)

    return f"{category}/{internal_name}"


def save_image_upload(file_storage: FileStorage | None, category: str = "images") -> str:
    """Simpan foto kemasan (untuk scan atau pengajuan jemput)."""
    return _save_validated_file(
        file_storage=file_storage,
        category=category,
        allowed_exts=ALLOWED_IMAGE_EXTENSIONS,
        max_bytes=MAX_IMAGE_BYTES,
        label="Foto kemasan",
    )


def save_nib_upload(file_storage: FileStorage | None) -> str:
    """Simpan dokumen NIB pengajuan mitra (PDF/JPG/PNG)."""
    return _save_validated_file(
        file_storage=file_storage,
        category="nib",
        allowed_exts=ALLOWED_NIB_EXTENSIONS,
        max_bytes=MAX_NIB_BYTES,
        label="Dokumen NIB",
    )


def resolve_upload_path(relative_path: str) -> Path | None:
    """Pastikan path relatif aman (mencegah path traversal) dan file benar ada."""
    if not relative_path or ".." in relative_path or relative_path.startswith("/"):
        return None
    upload_root = Path(current_app.config["UPLOAD_ROOT"]).resolve()
    full_path = (upload_root / relative_path).resolve()
    try:
        full_path.relative_to(upload_root)
    except ValueError:
        return None
    return full_path if full_path.is_file() else None
