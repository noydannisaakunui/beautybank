# Beauty Bank — Platform Bank Sampah Kemasan Kosmetik

Aplikasi web responsif yang dibangun sesuai spesifikasi **PRD Beauty Bank v1.0** menggunakan Python Flask, SQLAlchemy ORM (SQLite), HTML/CSS/Bootstrap/Jinja2, dan Leaflet + OpenStreetMap.

---

## 1. Fitur Utama (Sesuai Scope MVP PRD)

- **Halaman Publik**: Beranda dinamis, Indeks Produk & status daur ulang (filter kategori + pencarian), Peta & daftar Lokasi drop-box (Leaflet + OSM + filter material), Edukasi artikel (`Published` saja), Dampak publik (berbasis setoran terverifikasi), Mitra Brand, Tentang Kami, Kontak, FAQ, S&K, Kebijakan Privasi, dan Chatbot FAQ.
- **Autentikasi & Akun**: Registrasi & login Penyetor, pengajuan kemitraan Pengepul/Brand (wajib unggah NIB, verifikasi Admin 1–3 hari kerja), login Admin internal (tanpa registrasi publik), dan reset kata sandi (token berlaku 15 menit & sekali pakai).
- **Area Penyetor**: Dashboard saldo/level lifetime, Scan kemasan berbasis foto (tab Barcode berstatus *segera hadir* sesuai BR-15), Setoran & Pengajuan Jemput (min. 2 kg, validasi tanggal, foto kemasan, timeline), Katalog Hadiah (Voucher/Produk/Donasi atomik), dan Akun (Voucher Saya, Riwayat Poin, Level & Badge, Edit Profil).
- **Portal Pengepul**: Kelola permintaan jemput (`Menunggu → Dijadwalkan → Selesai` atau `Ditolak`), catat & verifikasi setoran drop-box, pengolahan batch berurutan (`Diterima → Pencucian → Pencacahan → Pelletizing → Siap jual`), stok siap jual otomatis, dan profil usaha.
- **Portal Brand**: Dashboard KPI brand, kelola voucher (tambah, aktif/nonaktif), daftar penukaran & tandai voucher digunakan (maksimal 1x), statistik komposisi material, dan profil brand.
- **Portal Admin**: Dashboard platform & audit log, CRUD Artikel Edukasi (Draft/Published), CRUD Lokasi Drop-box dengan map pin picker, pengaturan tarif poin per material (snapshot transaksi lama tetap), verifikasi pengajuan mitra + lihat NIB privat, dan Laporan per periode + ekspor CSV.
- **Fondasi Visual (Bagian 21 PRD)**: Design tokens warna hangat pink & hijau di `tokens.css`, mode terang + mode gelap (mengikuti sistem + tombol override manual), kontras teks `#111` di atas `#FF7D99` dan `pink-600` (`#C93E5F`) di atas latar putih, font Plus Jakarta Sans & Lora sesuai aturan.

---

## 2. Struktur Kode (Mudah Dibaca & Dimodifikasi)

```text
beautybank/
├── app.py                        # Entry point menjalankan server web
├── config.py                     # Konfigurasi development / testing / production
├── requirements.txt              # Dependensi Python
├── .env.example                  # Template variabel environment (SMTP, AI, Secret)
├── beautybank/
│   ├── __init__.py               # Application factory create_app()
│   ├── constants.py              # Semua aturan bisnis, enum, tarif awal, level (UBAH DI SINI)
│   ├── extensions.py             # SQLAlchemy + PRAGMA foreign_keys=ON untuk SQLite
│   ├── models.py                 # Model database lengkap (Bagian 12 PRD)
│   ├── utils/
│   │   ├── auth.py               # Session & RBAC decorators (@login_required, @role_required)
│   │   ├── csrf.py               # Proteksi CSRF untuk form & fetch API
│   │   ├── files.py              # Validasi & penyimpanan aman NIB/foto di instance/uploads/
│   │   ├── formatting.py         # Format tanggal WIB (Asia/Jakarta), angka, berat, badge
│   │   └── audit.py              # Pencatatan AuditLog administratif
│   ├── services/
│   │   ├── points.py             # Kalkulasi poin (Decimal), level lifetime, saldo ledger
│   │   ├── transactions.py       # Transaksi atomik (setoran, jemput, tukar, donasi, batch)
│   │   ├── ai_scan.py            # Adapter AI Scan foto (+ fallback deterministik lokal)
│   │   ├── faq_bot.py            # Chatbot FAQ publik (tanpa akses data privat)
│   │   └── mailer.py             # Pengiriman email reset password (SMTP / log dev)
│   ├── blueprints/               # Route dipisah rapi per domain:
│   │   ├── public.py             # Halaman publik
│   │   ├── auth.py               # Masuk, daftar, kemitraan, lupa/reset sandi
│   │   ├── penyetor.py           # Area Penyetor
│   │   ├── pengepul.py           # Portal Pengepul
│   │   ├── brand.py              # Portal Brand
│   │   ├── admin.py              # Portal Admin
│   │   ├── files.py              # Akses file privat (NIB, foto jemput/scan) dengan otorisasi
│   │   └── api_v1.py             # REST JSON API pada prefix /api/v1
│   ├── static/
│   │   ├── css/tokens.css        # Design tokens warna & font (terang & gelap)
│   │   ├── css/style.css         # Gaya komponen UI
│   │   └── js/                   # theme.js, chatbot.js, maps.js
│   └── templates/                # Jinja2 templates dipisah per domain & layout
├── scripts/
│   ├── seed_dev.py               # Seed data contoh khusus development
│   ├── create_admin.py           # Prosedur bootstrap akun Admin internal
│   ├── backup_db.py              # Backup & cek integritas database SQLite
│   └── restore_db.py             # Restore database SQLite dari backup
└── tests/                        # Suite pengujian otomatis pytest
```

**Tips modifikasi manual:**
- Ubah aturan bisnis (material, tarif awal, minimal berat jemput, batas level, tahap batch) cukup di `beautybank/constants.py`.
- Ubah warna atau font seluruh aplikasi cukup di `beautybank/static/css/tokens.css`.
- Tambah/ubah logika transaksi poin atau stok di `beautybank/services/transactions.py`.

---

## 3. Setup Development & Menjalankan Aplikasi

```bash
# 1. Buat virtual environment & pasang dependensi
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 2. (Opsional) Isi data contoh development
.venv/bin/python scripts/seed_dev.py

# 3. Jalankan server pengembangan
.venv/bin/python app.py
```

Aplikasi berjalan di: `http://127.0.0.1:5001`

### Akun Uji Development (setelah menjalankan `scripts/seed_dev.py`)

| Peran    | Email                     | Kata Sandi    |
| -------- | ------------------------- | ------------- |
| Penyetor | `sari@beautybank.test`    | `Penyetor123!` |
| Pengepul | `pengepul@beautybank.test`| `Pengepul123!` |
| Brand    | `brand@beautybank.test`   | `Brand123!`    |
| Admin    | `admin@beautybank.test`   | `Admin123!`    |

---

## 4. Prosedur Bootstrap Admin Produksi

Di lingkungan produksi, **jangan** jalankan `seed_dev.py`. Buat akun Admin internal pertama secara eksplisit:

```bash
FLASK_ENV=production .venv/bin/python scripts/create_admin.py \
  --name "Admin Beauty Bank" \
  --email "admin@domainanda.id" \
  --password "KataSandiKuat!2026"
```

---

## 5. Backup & Restore Database

```bash
# Membuat backup terverifikasi di folder backups/
.venv/bin/python scripts/backup_db.py

# Mengembalikan database dari file backup
.venv/bin/python scripts/restore_db.py --backup backups/beautybank_dev_backup_YYYYMMDD_HHMMSS.db
```

---

## 6. Menjalankan Pengujian Otomatis

```bash
.venv/bin/pytest -v
```

---


## 7. Ringkasan Endpoint REST API (`/api/v1`)

Seluruh endpoint JSON sesuai PRD Bagian 13 tersedia di `beautybank/blueprints/api_v1.py`:
- **Auth**: `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `POST /api/v1/auth/logout`, `POST /api/v1/auth/forgot-password`, `POST /api/v1/auth/reset-password`, `POST /api/v1/partner-applications`, `GET /api/v1/partner-applications/me`
- **Publik**: `GET /api/v1/products`, `GET /api/v1/products/<id>`, `POST /api/v1/scans/photo`, `GET /api/v1/locations`, `GET /api/v1/locations/<id>`, `GET /api/v1/articles`, `GET /api/v1/articles/<id>`, `GET /api/v1/impact`, `GET /api/v1/brands`, `POST /api/v1/faq/chat`
- **Penyetor**: `GET/PATCH /api/v1/me`, `GET /api/v1/me/points`, `GET /api/v1/me/points/ledger`, `GET /api/v1/me/deposits`, `GET/POST /api/v1/pickup-requests`, `GET /api/v1/pickup-requests/<id>`, `GET /api/v1/rewards`, `POST /api/v1/redemptions`, `GET /api/v1/me/redemptions`, `GET /api/v1/donation-programs`, `POST /api/v1/donations`
- **Pengepul**: `GET /api/v1/collector/requests`, `PATCH /api/v1/collector/requests/<id>`, `POST /api/v1/collector/deposits`, `GET/POST /api/v1/collector/batches`, `PATCH /api/v1/collector/batches/<id>/stage`, `GET /api/v1/collector/stock`, `GET/PATCH /api/v1/collector/profile`
- **Brand**: `GET /api/v1/brand/dashboard`, `GET/POST /api/v1/brand/rewards`, `PATCH /api/v1/brand/rewards/<id>`, `GET /api/v1/brand/redemptions`, `PATCH /api/v1/brand/redemptions/<id>/use`, `GET /api/v1/brand/statistics`, `GET/PATCH /api/v1/brand/profile`
- **Admin**: `GET /api/v1/admin/dashboard`, `GET/POST /api/v1/admin/articles`, `PATCH/DELETE /api/v1/admin/articles/<id>`, `GET/POST /api/v1/admin/locations`, `PATCH/DELETE /api/v1/admin/locations/<id>`, `GET/PATCH /api/v1/admin/point-rates`, `GET /api/v1/admin/partner-applications`, `PATCH /api/v1/admin/partner-applications/<id>`, `GET /api/v1/admin/reports`, `GET /api/v1/admin/reports/export`
