"""Layanan Chatbot FAQ publik Beauty Bank (FR-15).

Aturan keamanan & privasi:
- Chatbot TIDAK BOLEH mengakses data akun pribadi, saldo poin, riwayat setoran, atau data privat mitra.
- Jawaban hanya merujuk pada informasi layanan umum dan panduan edukasi publik.
- Selalu menyertakan disclaimer bahwa status penerimaan resmi merujuk pada Indeks Produk.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request

from flask import current_app

DISCLAIMER_TEXT = (
    "Dijawab oleh AI, bisa keliru. Status penerimaan kemasan resmi selalu merujuk ke Indeks Produk."
)


class FaqServiceError(RuntimeError):
    """Error ketika layanan chatbot tidak dapat menjawab."""


def answer_faq_question(question: str) -> dict:
    """Jawab pertanyaan umum tentang layanan Beauty Bank."""
    clean_q = (question or "").strip()
    if not clean_q:
        raise ValueError("Pertanyaan tidak boleh kosong.")

    endpoint = current_app.config.get("FAQ_LLM_ENDPOINT", "").strip()
    api_key = current_app.config.get("FAQ_LLM_API_KEY", "").strip()
    if endpoint:
        answer_text = _call_external_llm(endpoint, api_key, clean_q)
    else:
        answer_text = _local_faq_answer(clean_q)

    return {
        "answer": answer_text,
        "disclaimer": DISCLAIMER_TEXT,
    }


def _call_external_llm(endpoint: str, api_key: str, question: str) -> str:
    try:
        payload = json.dumps(
            {
                "system": (
                    "Anda asisten FAQ publik Beauty Bank (bank sampah kemasan kosmetik). "
                    "Jawab singkat dalam Bahasa Indonesia. Jangan mengakses data pribadi/saldo akun. "
                    "Arahkan pengecekan status kemasan resmi ke Indeks Produk."
                ),
                "question": question,
            }
        ).encode("utf-8")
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
        return str(data.get("answer", "")).strip() or _local_faq_answer(question)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError) as exc:
        raise FaqServiceError("Layanan chatbot sedang sibuk. Silakan coba lagi beberapa saat lagi.") from exc


def _local_faq_answer(question: str) -> str:
    q = question.lower()

    # Tolak dengan sopan permintaan data pribadi/akun (FR-15)
    if any(k in q for k in ("saldo saya", "poin saya", "riwayat saya", "transaksi saya", "akun saya", "password")):
        return (
            "Maaf, saya tidak memiliki akses ke data pribadi, saldo poin, atau riwayat transaksi akun Anda. "
            "Silakan masuk dan buka menu Akun atau Setoran untuk melihat data milik Anda."
        )

    if any(k in q for k in ("cara setor", "setor kemasan", "drop-box", "dropbox")):
        return (
            "Cara setor kemasan: (1) Kosongkan dan bilas kemasan, pisahkan tutup sesuai material. "
            "(2) Bawa ke lokasi drop-box aktif di menu Lokasi, atau ajukan jemput (minimal 2 kg) di menu Setoran. "
            "Poin dihitung setelah petugas menimbang dan memverifikasi berat aktual."
        )

    if any(k in q for k in ("botol", "daur ulang", "material", "sachet", "lipstik", "bisa didaur")):
        return (
            "Beauty Bank mendukung material PET, HDPE, PP, Kaca, dan Aluminium. "
            "Botol skincare PET/HDPE umumnya bisa diterima dalam kondisi kosong dan bersih, sedangkan sachet multilayer belum diterima. "
            "Untuk status resmi tiap produk, silakan periksa halaman Indeks Produk."
        )

    if any(k in q for k in ("tukar poin", "hadiah", "voucher", "donasi", "level")):
        return (
            "Poin dari setoran terverifikasi bisa ditukarkan di Katalog Hadiah menjadi voucher brand, produk, atau donasi poin. "
            "Penukaran mengurangi saldo aktif, tetapi tidak menurunkan level lifetime Anda."
        )

    if any(k in q for k in ("jemput", "pickup", "minimal", "kg")):
        return (
            "Layanan penjemputan tersedia untuk Penyetor dengan perkiraan berat minimal 2 kg. "
            "Buka menu Setoran lalu klik Ajukan jemput, isi material, estimasi berat, alamat, jadwal, dan unggah foto kemasan. "
            "Jadwal akan dikonfirmasi oleh mitra Pengepul."
        )

    if any(k in q for k in ("tarif", "berapa poin", "hitung poin")):
        return (
            "Poin dihitung dari berat aktual setoran terverifikasi dikalikan tarif poin material "
            "(tarif awal: PET 10, HDPE 12, PP 8, Kaca 6, Aluminium 20 poin/kg), dibulatkan ke bilangan bulat terdekat."
        )

    if any(k in q for k in ("mitra", "pengepul", "brand", "nib")):
        return (
            "Untuk bergabung sebagai mitra Pengepul atau Brand, buka halaman Daftar lalu pilih peran yang diinginkan. "
            "Lengkapi identitas usaha dan unggah dokumen NIB. Pengajuan diverifikasi Admin dalam 1–3 hari kerja."
        )

    return (
        "Saya siap membantu pertanyaan umum tentang Beauty Bank, seperti cara setor kemasan, "
        "material yang diterima, layanan penjemputan (min. 2 kg), poin, dan penukaran hadiah. "
        "Untuk status penerimaan kemasan resmi, silakan cek menu Indeks Produk."
    )
