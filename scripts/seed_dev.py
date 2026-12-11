"""Script seed data DEVELOPMENT untuk Beauty Bank (PRD Bagian 17).

PENTING:
- Script ini HANYA untuk environment development/demo lokal.
- Dilarang dijalankan otomatis di environment produksi.
"""

from __future__ import annotations

import os
import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from beautybank import create_app
from beautybank.constants import (
    ARTICLE_STATUS_DRAFT,
    ARTICLE_STATUS_PUBLISHED,
    LOCATION_STATUS_ACTIVE,
    PARTNER_STATUS_APPROVED,
    PARTNER_STATUS_PENDING,
    ROLE_ADMIN,
    ROLE_BRAND,
    ROLE_PENGEPUL,
    ROLE_PENYETOR,
)
from beautybank.extensions import db
from beautybank.models import (
    Article,
    BrandProfile,
    CollectorProfile,
    DonationProgram,
    Location,
    PartnerApplication,
    ProcessingBatch,
    Product,
    Reward,
    User,
    utc_now,
)
from beautybank.services.transactions import (
    advance_batch_stage,
    create_pickup_request,
    create_processing_batch,
    create_verified_dropbox_deposit,
    redeem_reward,
)


def _create_dummy_nib(app) -> str:
    nib_dir = Path(app.config["UPLOAD_ROOT"]) / "nib"
    nib_dir.mkdir(parents=True, exist_ok=True)
    sample_file = nib_dir / "demo_nib.pdf"
    if not sample_file.exists():
        sample_file.write_bytes(b"%PDF-1.4\n% Demo NIB file for development seed\n")
    return "nib/demo_nib.pdf"


def seed_development_data(app=None) -> None:
    if os.environ.get("FLASK_ENV") == "production":
        raise SystemExit("ERROR: seed_dev.py tidak boleh dijalankan di environment production.")

    app = app or create_app("development")
    with app.app_context():
        if User.query.filter_by(email="sari@beautybank.test").first() is not None:
            print("Data seed development sudah tersedia. Tidak ada perubahan dilakukan.")
            return

        nib_path = _create_dummy_nib(app)

        # 1. Akun uji 4 role
        admin = User(name="Admin Beauty Bank", email="admin@beautybank.test", role=ROLE_ADMIN, status="active")
        admin.set_password("Admin123!")

        sari = User(
            name="Sari",
            email="sari@beautybank.test",
            phone="0812-3456-7890",
            address="Jl. Margonda Raya No. 45, Depok",
            role=ROLE_PENYETOR,
            status="active",
        )
        sari.set_password("Penyetor123!")

        dimas = User(
            name="Dimas",
            email="dimas@beautybank.test",
            phone="0813-2222-3333",
            address="Jl. Kukusan Teknik No. 12, Depok",
            role=ROLE_PENYETOR,
            status="active",
        )
        dimas.set_password("Penyetor123!")

        pengepul_user = User(
            name="Budi Santoso",
            email="pengepul@beautybank.test",
            phone="0812-9000-1111",
            address="Jl. Raya Bogor KM 31, Depok",
            role=ROLE_PENGEPUL,
            status="active",
        )
        pengepul_user.set_password("Pengepul123!")

        pending_collector = User(
            name="Rina Wijaya",
            email="ecocycle@beautybank.test",
            phone="0819-8888-7777",
            address="Jl. Lenteng Agung No. 88, Jakarta Selatan",
            role=ROLE_PENGEPUL,
            status="pending",
        )
        pending_collector.set_password("Pengepul123!")

        brand_a_user = User(
            name="Nadia (Merek A)",
            email="brand@beautybank.test",
            phone="0811-7777-8888",
            role=ROLE_BRAND,
            status="active",
        )
        brand_a_user.set_password("Brand123!")

        brand_b_user = User(
            name="Raka (Merek B)",
            email="merekb@beautybank.test",
            phone="0811-5555-6666",
            role=ROLE_BRAND,
            status="active",
        )
        brand_b_user.set_password("Brand123!")

        db.session.add_all([admin, sari, dimas, pengepul_user, pending_collector, brand_a_user, brand_b_user])
        db.session.flush()

        # 2. Profil Mitra & Pengajuan Mitra
        collector_profile = CollectorProfile(
            user_id=pengepul_user.id,
            business_name="CV Hijau Lestari",
            pic_name="Budi Santoso",
            phone=pengepul_user.phone,
            warehouse_address=pengepul_user.address,
            operating_area="Depok & Jakarta Selatan",
            accepted_materials_csv="PET,HDPE,PP,Kaca,Aluminium",
        )
        db.session.add(collector_profile)
        db.session.add(
            PartnerApplication(
                user_id=pengepul_user.id,
                partner_type=ROLE_PENGEPUL,
                business_name="CV Hijau Lestari",
                pic_name="Budi Santoso",
                email=pengepul_user.email,
                phone=pengepul_user.phone,
                address=pengepul_user.address,
                operating_area="Depok & Jakarta Selatan",
                materials_csv="PET,HDPE,Kaca",
                nib_file_path=nib_path,
                status=PARTNER_STATUS_APPROVED,
                reviewed_by=admin.id,
                reviewed_at=utc_now(),
            )
        )
        db.session.add(
            PartnerApplication(
                user_id=pending_collector.id,
                partner_type=ROLE_PENGEPUL,
                business_name="PT Eco Cycle",
                pic_name="Rina Wijaya",
                email=pending_collector.email,
                phone=pending_collector.phone,
                address=pending_collector.address,
                operating_area="Jakarta Selatan",
                materials_csv="PET,PP",
                nib_file_path=nib_path,
                status=PARTNER_STATUS_PENDING,
            )
        )

        brand_a = BrandProfile(
            user_id=brand_a_user.id,
            brand_name="Merek A",
            category="Skincare",
            program_summary="3 lokasi pengumpulan · voucher diskon 20%",
            program_detail="Kembalikan botol skincare PET & HDPE bersih untuk ditukar voucher potongan belanja.",
            contact_email="sustainability@mereka.id",
            website="https://mereka.example.com",
            is_active=True,
        )
        brand_b = BrandProfile(
            user_id=brand_b_user.id,
            brand_name="Merek B",
            category="Makeup",
            program_summary="Voucher belanja Rp50.000",
            program_detail="Program take-back kemasan lipstik dan maskara yang sudah dibersihkan.",
            contact_email="halo@merekb.id",
            website="https://merekb.example.com",
            is_active=True,
        )
        db.session.add_all([brand_a, brand_b])
        db.session.flush()

        # 3. Indeks Produk (FR-03)
        products = [
            Product(name="Serum wajah 30 ml", brand_name="Merek A", category="Skincare", material="PET, PP", recycle_status="Bisa", preparation_instructions="Kosongkan isi, bilas botol, pisahkan tutup pipet PP dari botol PET."),
            Product(name="Lipstik tabung", brand_name="Merek B", category="Makeup", material="Aluminium, PP", recycle_status="Dengan syarat", preparation_instructions="Bersihkan sisa lipstik dengan tisu dan pisahkan tutup plastik jika memungkinkan."),
            Product(name="Sachet shampo", brand_name="Merek C", category="Rambut", material="Multilayer", recycle_status="Belum diterima", preparation_instructions="Kemasan sachet multilayer belum dapat diproses oleh mitra daur ulang saat ini."),
            Product(name="Botol toner 150 ml", brand_name="Merek A", category="Skincare", material="HDPE", recycle_status="Bisa", preparation_instructions="Bilas bersih dan keringkan sebelum dimasukkan ke drop-box."),
            Product(name="Body lotion 200 ml", brand_name="Merek D", category="Tubuh", material="PET", recycle_status="Bisa", preparation_instructions="Kosongkan botol dan lepas pompa sebelum disetor."),
            Product(name="Maskara", brand_name="Merek B", category="Makeup", material="PP, Aluminium", recycle_status="Dengan syarat", preparation_instructions="Bersihkan sikat aplikator sebelum menyetor tabung maskara."),
            Product(name="Conditioner 150 ml", brand_name="Merek C", category="Rambut", material="HDPE", recycle_status="Bisa", preparation_instructions="Bilas hingga bebas busa dan keringkan."),
            Product(name="Jar krim malam 50 ml", brand_name="Merek A", category="Skincare", material="Kaca", recycle_status="Bisa", preparation_instructions="Bersihkan sisa krim dan pisahkan tutup plastik dari jar kaca."),
        ]
        db.session.add_all(products)

        # 4. Lokasi Drop-box (FR-05)
        loc_perpus = Location(
            name="Perpustakaan Pusat UI",
            address="Lobi utama, lantai 1, Kampus UI Depok",
            lat=-6.3646,
            lng=106.8286,
            accepted_materials_csv="PET,HDPE,Kaca,Aluminium",
            opening_hours="08.00 - 16.00",
            closing_time="16.00",
            status=LOCATION_STATUS_ACTIVE,
        )
        loc_rektorat = Location(
            name="Rektorat UI",
            address="Samping pos satpam, Kampus UI Depok",
            lat=-6.3679,
            lng=106.8271,
            accepted_materials_csv="PET,HDPE,Kaca",
            opening_hours="08.00 - 16.00",
            closing_time="16.00",
            status=LOCATION_STATUS_ACTIVE,
        )
        loc_fmipa = Location(
            name="FMIPA UI",
            address="Selasar gedung A, Kampus UI Depok",
            lat=-6.3698,
            lng=106.8260,
            accepted_materials_csv="PP,PET",
            opening_hours="08.00 - 16.00",
            closing_time="16.00",
            status=LOCATION_STATUS_ACTIVE,
        )
        loc_vokasi = Location(
            name="Vokasi UI",
            address="Lobi gedung utama (titik sementara tanpa koordinat peta)",
            lat=None,
            lng=None,
            accepted_materials_csv="PET,PP,Aluminium",
            opening_hours="08.00 - 15.00",
            closing_time="15.00",
            status=LOCATION_STATUS_ACTIVE,
        )
        db.session.add_all([loc_perpus, loc_rektorat, loc_fmipa, loc_vokasi])
        db.session.flush()

        # 5. Artikel Edukasi (Published + 1 Draft untuk uji BR-16)
        articles = [
            Article(
                title="Cara memilah kemasan kosmetik",
                topic="Pemilahan",
                summary="Langkah praktis membersihkan dan memisahkan komponen kemasan kosmetik sebelum disetor.",
                content=(
                    "1. Habiskan seluruh isi produk kosmetik Anda.\n"
                    "2. Bilas wadah dengan air hangat hingga sisa krim atau minyak hilang.\n"
                    "3. Pisahkan tutup, pipet, dan badan botol berdasarkan jenis material (PET, HDPE, PP, Kaca, Aluminium).\n"
                    "4. Keringkan kemasan agar tidak berjamur saat disimpan sebelum dibawa ke drop-box."
                ),
                read_minutes=3,
                status=ARTICLE_STATUS_PUBLISHED,
                published_at=utc_now(),
                author_id=admin.id,
            ),
            Article(
                title="Apa itu program take-back kemasan?",
                topic="Daur ulang",
                summary="Mengenal kerja sama brand kecantikan dalam mengumpulkan kembali kemasan pascakonsumen.",
                content=(
                    "Program take-back adalah inisiatif di mana brand kecantikan memfasilitasi pengembalian kemasan kosong "
                    "dari konsumen melalui jaringan drop-box dan pengepul terverifikasi agar materialnya dapat diolah kembali."
                ),
                read_minutes=4,
                status=ARTICLE_STATUS_PUBLISHED,
                published_at=utc_now(),
                author_id=admin.id,
            ),
            Article(
                title="Cara mengumpulkan poin lebih cepat",
                topic="Poin",
                summary="Pahami tarif poin per material dan manfaat level lifetime di Beauty Bank.",
                content=(
                    "Setiap material memiliki tarif poin per kilogram berbeda (misalnya Aluminium 20 poin/kg dan HDPE 12 poin/kg). "
                    "Kumpulkan kemasan bersama keluarga atau teman untuk memenuhi minimal 2 kg layanan penjemputan gratis."
                ),
                read_minutes=3,
                status=ARTICLE_STATUS_PUBLISHED,
                published_at=utc_now(),
                author_id=admin.id,
            ),
            Article(
                title="Draf internal: panduan donasi poin akhir tahun",
                topic="Poin",
                summary="Artikel draft yang tidak boleh terlihat oleh pengunjung publik.",
                content="Konten draft internal untuk pengujian publikasi oleh Admin.",
                read_minutes=2,
                status=ARTICLE_STATUS_DRAFT,
                author_id=admin.id,
            ),
        ]
        db.session.add_all(articles)

        # 6. Hadiah & Program Donasi
        reward_1 = Reward(
            brand_id=brand_a.id,
            name="Diskon 20% semua produk",
            description="Voucher potongan harga 20% di gerai resmi Merek A.",
            reward_type="Voucher",
            point_cost=100,
            stock=50,
            active=True,
            terms="Berlaku untuk pembelian minimal Rp100.000.",
            expiry_date=date.today() + timedelta(days=120),
        )
        reward_2 = Reward(
            brand_id=brand_b.id,
            name="Voucher belanja Rp50.000",
            description="Potongan langsung Rp50.000 untuk koleksi makeup Merek B.",
            reward_type="Voucher",
            point_cost=200,
            stock=12,
            active=True,
            terms="Berlaku 1x penukaran per transaksi.",
            expiry_date=date.today() + timedelta(days=90),
        )
        reward_3 = Reward(
            brand_id=brand_a.id,
            name="Travel Kit Skincare Mini",
            description="Paket produk ukuran travel dari Merek A (ambil di gerai mitra).",
            reward_type="Produk",
            point_cost=300,
            stock=0,
            active=True,
            terms="Tunjukkan kode klaim di gerai mitra Merek A.",
            expiry_date=date.today() + timedelta(days=60),
        )
        donasi_1 = DonationProgram(
            name="Donasi ke Yayasan Hijau",
            description="Dukung penanaman mangrove dan edukasi sampah pesisir bersama Yayasan Hijau.",
            beneficiary="Yayasan Hijau Indonesia",
            min_points=50,
            active=True,
        )
        db.session.add_all([reward_1, reward_2, reward_3, donasi_1])
        db.session.commit()

        # 7. Setoran terverifikasi, penukaran voucher, permintaan jemput, dan batch pengolahan
        create_verified_dropbox_deposit(
            depositor=sari,
            actor=pengepul_user,
            location=loc_rektorat,
            material="HDPE",
            actual_weight=Decimal("10.00"),
            product_note="Botol toner Merek A · HDPE",
            item_count=18,
        )
        create_verified_dropbox_deposit(
            depositor=sari,
            actor=pengepul_user,
            location=loc_fmipa,
            material="PET",
            actual_weight=Decimal("8.50"),
            product_note="Serum 30 ml Merek A · PET",
            item_count=22,
        )
        create_verified_dropbox_deposit(
            depositor=sari,
            actor=pengepul_user,
            location=loc_perpus,
            material="Aluminium",
            actual_weight=Decimal("20.00"),
            product_note="Tabung kosmetik Aluminium",
            item_count=35,
        )
        create_verified_dropbox_deposit(
            depositor=dimas,
            actor=pengepul_user,
            location=loc_perpus,
            material="Kaca",
            actual_weight=Decimal("5.50"),
            product_note="Jar krim kaca",
            item_count=14,
        )

        # Penukaran 1 voucher oleh Sari
        redeem_reward(sari, reward_1.id)

        # Permintaan jemput berstatus Menunggu
        create_pickup_request(
            user=sari,
            material="PET",
            estimated_weight=Decimal("3.00"),
            address=sari.address,
            requested_at=utc_now() + timedelta(days=2),
            note="Sudah dicuci dan dipisahkan berdasarkan warna.",
        )

        # Batch pengolahan Pengepul (1 sedang berjalan, 1 selesai -> otomatis masuk ReadyStock)
        b1 = create_processing_batch(pengepul_user, "PET", Decimal("18.00"))
        advance_batch_stage(b1, pengepul_user)  # Pencucian

        b2 = create_processing_batch(pengepul_user, "Kaca", Decimal("24.00"))
        for _ in range(4):  # Diterima -> Pencucian -> Pencacahan -> Pelletizing -> Siap jual
            advance_batch_stage(b2, pengepul_user)

        print("Seed data development Beauty Bank berhasil dibuat!")
        print("Akun uji development:")
        print("  Penyetor : sari@beautybank.test / Penyetor123!")
        print("  Pengepul : pengepul@beautybank.test / Pengepul123!")
        print("  Brand    : brand@beautybank.test / Brand123!")
        print("  Admin    : admin@beautybank.test / Admin123!")


if __name__ == "__main__":
    seed_development_data()
