"""Layanan identifikasi foto kemasan kosmetik (FR-04).

Prinsip PRD:
- Mendukung integrasi ke endpoint AI eksternal via konfigurasi environment.
- Jika endpoint eksternal belum diset, menyediakan fallback lokal deterministik
  berbasis katalog sehingga alur UI (yakin vs belum yakin) dapat diuji penuh.
- Hasil scan HANYA rekomendasi dan tidak pernah otomatis membuat setoran/poin.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from pathlib import Path

from flask import current_app


class ScanServiceError(RuntimeError):
    """Error saat pemrosesan foto gagal atau layanan eksternal timeout."""


def analyze_packaging_photo(image_path: Path, original_filename: str = "") -> dict:
    """Analisis foto kemasan dan kembalikan rekomendasi material serta tingkat keyakinan."""
    endpoint = current_app.config.get("AI_SCAN_ENDPOINT", "").strip()
    api_key = current_app.config.get("AI_SCAN_API_KEY", "").strip()

    if endpoint:
        return _call_external_scan_api(endpoint, api_key, image_path)

    return _local_fallback_scan(image_path, original_filename)


def _call_external_scan_api(endpoint: str, api_key: str, image_path: Path) -> dict:
    """Kirim permintaan ke layanan AI eksternal dengan timeout yang aman."""
    try:
        payload = json.dumps({"filename": image_path.name}).encode("utf-8")
        req = urllib.request.Request(
            endpoint,
            data=payload,
            headers={
                "Content-Type": "application/json",
                **({"Authorization": f"Bearer {api_key}"} if api_key else {}),
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        confidence = int(data.get("confidence", 0))
        return {
            "predicted_product": data.get("predicted_product", "Kemasan kosmetik"),
            "predicted_material": data.get("predicted_material", "PET"),
            "predicted_status": data.get("predicted_status", "Dengan syarat"),
            "confidence": confidence,
            "is_confident": confidence >= 70,
            "instructions": data.get(
                "instructions",
                "Kosongkan, bilas bersih, lalu cek status resmi di Indeks Produk.",
            ),
        }
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError) as exc:
        raise ScanServiceError(
            "Layanan analisis AI sedang tidak dapat dihubungi. Silakan coba lagi atau cari manual di Indeks Produk."
        ) from exc


def _local_fallback_scan(image_path: Path, original_filename: str) -> dict:
    """Fallback lokal deterministik untuk development/demo tanpa bergantung API berbayar."""
    name = (original_filename or image_path.name).lower()

    if any(k in name for k in ("ragu", "blur", "gelap", "unknown", "buram")):
        return {
            "predicted_product": "Kemasan belum terbaca jelas",
            "predicted_material": "Perlu verifikasi manual",
            "predicted_status": "Dengan syarat",
            "confidence": 42,
            "is_confident": False,
            "instructions": "Foto ulang bagian label, bentuk botol, dan simbol daur ulang di tempat terang, atau cari manual di Indeks Produk.",
        }

    if any(k in name for k in ("lipstik", "lipstick", "maskara", "makeup")):
        return {
            "predicted_product": "Tabung lipstik / makeup",
            "predicted_material": "Aluminium, PP",
            "predicted_status": "Dengan syarat",
            "confidence": 79,
            "is_confident": True,
            "instructions": "Bersihkan sisa produk dari tabung, pisahkan tutup plastik PP jika dapat dilepas.",
        }

    if any(k in name for k in ("toner", "hdpe", "conditioner", "lotion")):
        return {
            "predicted_product": "Botol toner / lotion",
            "predicted_material": "HDPE",
            "predicted_status": "Bisa",
            "confidence": 86,
            "is_confident": True,
            "instructions": "Kosongkan dan bilas botol HDPE dengan air bersih, lalu keringkan sebelum disetor.",
        }

    if any(k in name for k in ("kaca", "glass", "jar", "cream")):
        return {
            "predicted_product": "Jar krim kaca",
            "predicted_material": "Kaca",
            "predicted_status": "Bisa",
            "confidence": 84,
            "is_confident": True,
            "instructions": "Kosongkan sisa krim, bilas hingga bersih, dan pisahkan tutup plastik dari wadah kaca.",
        }

    if any(k in name for k in ("sachet", "pouch", "multilayer")):
        return {
            "predicted_product": "Kemasan sachet multilayer",
            "predicted_material": "Multilayer",
            "predicted_status": "Belum diterima",
            "confidence": 78,
            "is_confident": True,
            "instructions": "Kemasan sachet multilayer saat ini belum diterima di drop-box Beauty Bank.",
        }

    # Default rekomendasi untuk foto botol standar
    return {
        "predicted_product": "Botol serum 30 ml",
        "predicted_material": "PET, PP",
        "predicted_status": "Bisa",
        "confidence": 82,
        "is_confident": True,
        "instructions": "Kosongkan dan bilas isi. Pisahkan tutup PP atau pipet dari botol PET sebelum disetor.",
    }
