# PRODUCT REQUIREMENTS DOCUMENT (PRD)

# Beauty Bank — Platform Bank Sampah Kemasan Kosmetik

**Versi:** 1.0  
**Status:** Final untuk acuan pengembangan MVP  
**Tanggal:** 27 November 2026  
**Platform:** Web responsif  
**Bahasa antarmuka:** Bahasa Indonesia  
**Baseline produk:** Prototype UI Beauty Bank  
**Dokumen pendukung:** Proposal PRD Beauty Bank (digunakan untuk memperjelas requirement fitur yang sudah ada di prototype, bukan untuk memperluas scope)
**Referensi layar:** tangkapan layar diambil dari prototype HTML (desktop 1280 px) dan disisipkan di akhir tiap FR terkait. File gambar ada di folder `screens/`.  

---

## 1. Ringkasan Produk

Beauty Bank adalah platform bank sampah digital yang berfokus pada pengumpulan kemasan produk kecantikan. Platform membantu pengunjung memahami layanan, mencari informasi produk dan material kemasan, menemukan lokasi drop-box atau pengepul, menyetor kemasan atau mengajukan penjemputan, memperoleh poin dari setoran yang diverifikasi, serta menukarkan poin dengan hadiah atau donasi.

Beauty Bank juga menyediakan area kerja bagi Pengepul untuk menangani permintaan dan pengolahan material, portal Brand untuk mengelola voucher dan melihat statistik program, serta panel Admin untuk mengelola konten, lokasi, aturan poin, mitra, dan laporan.

PRD ini mempertahankan scope fitur prototype. Detail validasi, alur, hak akses, status, dan perilaku sistem dijabarkan agar fitur yang telah dirancang dapat diimplementasikan secara konsisten. Tidak ada fitur baru di luar scope produk yang ditetapkan.

## 2. Tujuan Produk

1. Memberikan informasi yang mudah diakses tentang kemasan kosmetik, material, dan status penerimaannya.
2. Mempermudah pengguna menemukan lokasi setor dan menggunakan layanan penjemputan.
3. Mencatat setoran terverifikasi dan memberikan poin sesuai material serta berat.
4. Menyediakan penukaran poin untuk hadiah/voucher dan donasi.
5. Mendukung proses operasional Pengepul dalam menangani permintaan, pencatatan material, dan batch pengolahan.
6. Memfasilitasi Brand dalam pengelolaan voucher dan pemantauan statistik program.
7. Memberikan Admin alat untuk mengelola konten, lokasi, aturan poin, pengajuan mitra, dan laporan.
8. Menampilkan edukasi dan dampak pengumpulan kemasan kepada publik.

## 3. Sasaran Pengguna dan Hak Akses

### 3.1 Tamu

Pengunjung tanpa akun. Dapat mengakses halaman publik dan informasi layanan.

### 3.2 Penyetor

Pengguna terdaftar yang menyetor kemasan, mengajukan jemput, melihat setoran dan poin, menukarkan reward, berdonasi, dan mengelola informasi akun.

### 3.3 Pengepul

Mitra pengumpulan/pengolahan yang telah disetujui. Mengelola permintaan jemput yang ditugaskan/tersedia pada area operasionalnya, status permintaan, batch pengolahan, stok siap jual, dan profil usaha.

### 3.4 Brand

Mitra brand yang telah disetujui. Mengelola voucher miliknya, melihat penukaran voucher, statistik, dan profil brand.

### 3.5 Admin

Pengelola internal Beauty Bank. Mengelola dashboard, artikel, lokasi drop-box, aturan poin, pengajuan mitra, dan laporan. Admin tidak membuat akun melalui registrasi publik; akun admin disediakan oleh tim internal.

### 3.6 Matriks akses

| Modul                                                  | Tamu                        | Penyetor                     | Pengepul                               | Brand                             | Admin                              |
| ------------------------------------------------------ | --------------------------- | ---------------------------- | -------------------------------------- | --------------------------------- | ---------------------------------- |
| Beranda, indeks produk, lokasi, edukasi, dampak, mitra | Lihat                       | Lihat                        | Lihat                                  | Lihat                             | Kelola/lihat sesuai modul          |
| Scan foto kemasan                                      | —                           | Gunakan                      | —                                      | —                                 | —                                  |
| Setoran & jemput                                       | —                           | Buat dan lihat milik sendiri | Proses permintaan yang dapat ditangani | —                                 | Lihat dan kelola operasional       |
| Poin, hadiah, donasi, voucher pengguna                 | —                           | Gunakan milik sendiri        | —                                      | Kelola voucher/penukaran miliknya | Kelola aturan dan data operasional |
| Pengolahan & stok                                      | —                           | —                            | Kelola milik pengepul                  | —                                 | Lihat/kelola bila diperlukan       |
| Konten & lokasi                                        | Lihat                       | Lihat                        | —                                      | —                                 | Kelola                             |
| Pengajuan mitra                                        | Daftar sebagai mitra        | —                            | Ajukan/lihat status                    | Ajukan/lihat status               | Verifikasi                         |
| Laporan                                                | Lihat laporan publik dampak | Lihat data milik sendiri     | Lihat data operasional sendiri         | Lihat statistik brand sendiri     | Kelola laporan platform            |

Akses terhadap data harus dibatasi pada role dan kepemilikan data. Pengguna tidak boleh melihat atau mengubah data transaksi milik pengguna lain kecuali Admin dalam fungsi pengelolaan.

## 4. Ruang Lingkup

### 4.1 In-scope

- Website responsif dengan halaman publik.
- Registrasi dan login Penyetor.
- Form pengajuan akun Pengepul dan Brand serta verifikasi Admin.
- Lupa kata sandi dan reset kata sandi.
- Indeks produk/kemasan, kategori, pencarian produsen, material, dan status penerimaan/daur ulang.
- Scan kemasan melalui foto (kamera atau galeri) dan tampilan hasil identifikasi.
- Peta dan daftar lokasi drop-box/pengepul serta filter material.
- Setoran di drop-box dan permintaan penjemputan.
- Riwayat setoran, status, dan timeline.
- Poin, level, progress level, riwayat poin, katalog hadiah, penukaran voucher/produk, donasi, dan voucher pengguna.
- Edukasi artikel dan filter topik.
- Halaman dampak publik.
- Daftar brand mitra.
- Chatbot FAQ.
- Dashboard Pengepul: permintaan, pengolahan batch, stok, akun.
- Dashboard Brand: dashboard ringkasan, voucher, penukaran, statistik, profil.
- Dashboard Admin: dashboard, konten, lokasi, poin, mitra, laporan.
- Tampilan mobile/responsif dan tema yang ditampilkan pada prototype.

### 4.2 Tidak termasuk scope MVP

- Aplikasi native iOS/Android.
- Scan barcode yang berfungsi (tab barcode hanya ditampilkan sebagai fitur belum tersedia).
- Pelacakan GPS real-time, navigasi turn-by-turn, atau pelacakan petugas.
- Marketplace produk kosmetik.
- Pembayaran uang atau payment gateway.
- Integrasi logistik pihak ketiga.
- Integrasi CRM/ERP brand.
- Pengelolaan fasilitas daur ulang pihak eksternal dan traceability material sampai produk akhir.
- Fitur bookmarking artikel.
- Chatbot yang mengakses data pribadi, saldo, atau transaksi akun.
- Kanal notifikasi SMS, WhatsApp, dan push notification.

## 5. Struktur Navigasi dan Halaman

### 5.1 Halaman publik

- Beranda
- Indeks Produk
- Lokasi
- Edukasi
- Dampak
- Mitra
- Tentang kami
- Kontak
- FAQ
- Syarat & Ketentuan
- Kebijakan Privasi
- Masuk/Daftar

### 5.2 Penyetor

- Dashboard
- Scan
- Setoran (tab Setoran, Jemput, Riwayat)
- Katalog Hadiah
- Donasi
- Akun (profil, level/badge, voucher saya, riwayat poin, riwayat setoran, bantuan, keluar)

### 5.3 Pengepul

- Dashboard
- Permintaan
- Pengolahan
- Stok
- Akun

### 5.4 Brand

- Dashboard
- Voucher
- Penukaran
- Statistik
- Profil

### 5.5 Admin

- Dashboard
- Konten
- Lokasi
- Poin
- Mitra
- Laporan

## 6. Alur Bisnis Utama

### 6.1 Pengguna baru menjadi Penyetor

1. Pengunjung membuka halaman Daftar.
2. Memilih role Penyetor.
3. Mengisi nama, email, kata sandi, konfirmasi kata sandi, dan persetujuan S&K.
4. Sistem memvalidasi data.
5. Sistem membuat akun dan mengarahkan pengguna ke dashboard setelah autentikasi berhasil.

### 6.2 Pengajuan kemitraan

1. Pengunjung memilih role Pengepul atau Brand.
2. Mengisi identitas usaha/brand, penanggung jawab, kontak, informasi usaha yang diminta form, kata sandi, dan dokumen NIB.
3. Mengirim pengajuan.
4. Pengajuan berstatus menunggu verifikasi.
5. Admin meninjau dan menyetujui atau menolak.
6. Jika disetujui, akun mitra aktif dan dapat masuk ke dashboard sesuai role. Jika ditolak, status penolakan ditampilkan.
7. Prototype menampilkan estimasi proses verifikasi 1–3 hari kerja.

### 6.3 Setoran melalui drop-box

1. Penyetor mencari lokasi drop-box dan melihat material yang diterima.
2. Penyetor membawa kemasan sesuai panduan.
3. Setoran dicatat/diinput dalam sistem oleh petugas yang berwenang.
4. Material dan berat aktual dicatat.
5. Setoran diverifikasi.
6. Poin dihitung dari berat aktual dan aturan poin material yang berlaku.
7. Setoran dan perubahan poin masuk ke riwayat Penyetor.

### 6.4 Permintaan jemput

1. Penyetor membuka form Jemput.
2. Memilih material, mengisi estimasi berat, alamat, tanggal dan waktu, catatan opsional, serta foto.
3. Sistem memvalidasi isian dan batas minimum berat 2 kg.
4. Permintaan dibuat dengan status Menunggu.
5. Pengepul menerima atau menolak permintaan.
6. Jika diterima, permintaan dijadwalkan dan status berubah menjadi Dijadwalkan.
7. Pengepul menyelesaikan penjemputan, mencatat berat aktual dan material, lalu menandai selesai.
8. Setoran diverifikasi dan poin ditambahkan berdasarkan berat aktual.
9. Penyetor melihat status dan timeline pada halaman Setoran.

### 6.5 Penukaran poin

1. Penyetor membuka katalog hadiah.
2. Memilih kategori dan item.
3. Sistem menampilkan kebutuhan poin, ketersediaan stok, dan detail reward.
4. Penyetor menukarkan reward jika saldo cukup dan reward tersedia.
5. Sistem mengurangi saldo poin, mengurangi stok bila reward memiliki stok, mencatat transaksi, dan menampilkan voucher/reward di akun.
6. Voucher yang memiliki kode dapat dilihat pada Voucher Saya dan digunakan sesuai ketentuan reward.

### 6.6 Donasi poin

1. Penyetor membuka pilihan donasi.
2. Memilih program donasi yang tersedia.
3. Menentukan jumlah poin yang didonasikan.
4. Sistem memastikan saldo cukup dan program aktif.
5. Sistem mengurangi saldo, mencatat donasi, dan menampilkan transaksi pada riwayat poin.

### 6.7 Pengolahan material oleh Pengepul

1. Pengepul menerima material/setoran dan membuat batch.
2. Batch mencatat material dan berat.
3. Pengepul memperbarui tahapan proses sesuai urutan.
4. Batch pada tahap akhir menjadi stok siap jual.
5. Stok siap jual ditampilkan pada menu Stok.

### 6.8 Pengelolaan voucher oleh Brand

1. Brand membuat voucher berisi nama, poin yang diperlukan, dan stok.
2. Voucher disimpan dan dapat diaktifkan atau dinonaktifkan.
3. Pengguna menukarkan voucher melalui katalog.
4. Brand melihat daftar penukaran dan statusnya.
5. Brand menandai voucher yang telah digunakan.

## 7. Kebutuhan Fungsional

Setiap requirement memiliki ID agar dapat digunakan dalam backlog dan pengujian.

### FR-01 — Autentikasi dan akun

**Penyetor:**

- Form registrasi terdiri dari nama, email, kata sandi, konfirmasi kata sandi, dan checkbox persetujuan.
- Email harus memiliki format valid dan unik.
- Kata sandi minimal 8 karakter. Form reset menampilkan panduan kombinasi huruf besar/kecil, angka, dan simbol.
- Login menggunakan email dan kata sandi.
- Checkbox “Ingat saya” tersedia di UI.
- Pengguna dapat logout.

**Pengepul/Brand:**

- Form mencakup nama usaha/brand, nama penanggung jawab, email, nomor HP, informasi alamat/area sesuai role, kata sandi, NIB, dan persetujuan.
- Dokumen NIB wajib diunggah untuk pengajuan mitra.
- Status pengajuan dapat dilihat.
- Akun mitra hanya dapat mengakses dashboard setelah disetujui Admin.

**Admin:**

- Tidak ada registrasi admin publik.
- Admin login dengan akun internal yang dibuat oleh pengelola.

**Reset kata sandi:**

- Pengguna memasukkan email untuk meminta link reset.
- Link reset berlaku 15 menit.
- Form kata sandi baru dan konfirmasi harus cocok.

**Acceptance criteria:**

- Email duplikat ditolak.
- Password dan konfirmasi yang tidak sama ditolak.
- Role yang belum disetujui tidak dapat mengakses dashboard mitra.
- Link reset kedaluwarsa atau telah digunakan tidak dapat dipakai kembali.
- Session berakhir sesuai mekanisme logout/expired session.

**Referensi layar prototype**

| | |
|---|---|
| ![Masuk (Penyetor)](screens/auth-masuk-penyetor.jpg)<br>Masuk (Penyetor) | ![Masuk (Pengepul)](screens/auth-masuk-pengepul.jpg)<br>Masuk (Pengepul) |
| ![Masuk (Brand)](screens/auth-masuk-brand.jpg)<br>Masuk (Brand) | ![Masuk (Admin)](screens/auth-masuk-admin.jpg)<br>Masuk (Admin) |
| ![Daftar Penyetor](screens/auth-daftar-penyetor.jpg)<br>Daftar Penyetor | ![Ajukan kemitraan (Pengepul)](screens/auth-ajukan-kemitraan-pengepul.jpg)<br>Ajukan kemitraan (Pengepul) |
| ![Ajukan kemitraan (Brand)](screens/auth-ajukan-kemitraan-brand.jpg)<br>Ajukan kemitraan (Brand) | ![Admin tidak bisa daftar sendiri](screens/auth-daftar-admin.jpg)<br>Admin tidak bisa daftar sendiri |
| ![Pengajuan terkirim](screens/auth-pengajuan-terkirim.jpg)<br>Pengajuan terkirim | ![Lupa kata sandi (1/2)](screens/auth-lupa-kata-sandi.jpg)<br>Lupa kata sandi (1/2) |
| ![Kata sandi baru (2/2)](screens/auth-kata-sandi-baru.jpg)<br>Kata sandi baru (2/2) |  |


### FR-02 — Beranda publik dan dashboard Penyetor

**Beranda publik menampilkan:** hero, CTA masuk/daftar, statistik kemasan terkumpul/penyetor aktif/drop-box aktif, langkah layanan, brand mitra, ringkasan dampak, dan navigasi ke layanan.

**Dashboard Penyetor menampilkan:** sapaan, saldo poin, level, progress level, CTA Setor/Jemput/Ajukan Jemput/Tukar Poin/Donasi, lokasi drop-box terdekat, artikel populer, dan akses ke daftar artikel.

**Acceptance criteria:**

- CTA mengarahkan ke halaman/form terkait.
- Statistik berasal dari data sistem; angka contoh prototype tidak digunakan sebagai angka produksi.
- Dashboard hanya menampilkan data pengguna yang sedang login.

**Referensi layar prototype**

| | |
|---|---|
| ![Beranda publik](screens/tamu-home.jpg)<br>Beranda publik | ![Dashboard Penyetor](screens/penyetor-beranda.jpg)<br>Dashboard Penyetor |


### FR-03 — Indeks Produk

- Menampilkan nama produk, produsen/brand, kategori, material kemasan, dan status penerimaan/daur ulang.
- Kategori filter: Semua, Skincare, Makeup, Rambut, Tubuh.
- Pencarian produk/produsen.
- Tombol Scan mengarahkan ke halaman Scan.
- Status yang tersedia pada UI: Bisa, Dengan syarat, Belum diterima.
- Detail produk menampilkan informasi yang tersedia pada katalog dan petunjuk penyiapan bila disediakan.

**Acceptance criteria:**

- Filter dan pencarian dapat digunakan bersamaan.
- Data hasil sesuai kata kunci dan kategori.
- Empty state muncul jika tidak ada hasil.
- Status dan petunjuk produk berasal dari katalog terkelola.

**Referensi layar prototype**

| | |
|---|---|
| ![Indeks Produk](screens/tamu-produk.jpg)<br>Indeks Produk |  |


### FR-04 — Scan kemasan berbasis foto

- Tab Foto kemasan tersedia sebagai fitur utama.
- Pengguna dapat mengambil foto dari kamera atau memilih file dari galeri.
- UI menyediakan instruksi foto bagian label, bentuk, dan simbol daur ulang.
- Sistem memproses foto dan menampilkan hasil identifikasi kemasan/material serta informasi status/petunjuk yang tersedia.
- Hasil scan bersifat rekomendasi dan tidak menggantikan status resmi Indeks Produk.
- Pengguna dapat mengulang foto atau melanjutkan pencarian manual melalui Indeks Produk.
- Tab Barcode ditampilkan sebagai belum tersedia; tidak melakukan scan barcode pada MVP.

**Acceptance criteria:**

- File foto yang tidak didukung atau gagal diproses menghasilkan pesan yang dapat dipahami.
- Hasil scan tidak otomatis membuat setoran atau memberikan poin.
- Pengguna dapat kembali ke Indeks Produk.

**Referensi layar prototype**

| | |
|---|---|
| ![Scan: awal](screens/scan-awal.jpg)<br>Scan: awal | ![Hasil scan (AI yakin)](screens/scan-hasil-yakin.jpg)<br>Hasil scan (AI yakin) |
| ![Hasil scan (AI belum yakin)](screens/scan-hasil-ragu.jpg)<br>Hasil scan (AI belum yakin) |  |


### FR-05 — Lokasi drop-box dan pengepul

- Menampilkan peta dan daftar lokasi.
- Filter material: Semua, PET, HDPE, PP, Kaca, Aluminium.
- Setiap lokasi menampilkan nama, alamat/patokan, material diterima, jam operasional/jam tutup, status, dan jarak jika tersedia.
- Detail lokasi menampilkan informasi titik.
- Link rute membuka layanan peta eksternal; aplikasi tidak menyediakan navigasi turn-by-turn.
- Lokasi nonaktif tidak ditawarkan sebagai lokasi setoran aktif.

**Acceptance criteria:**

- Filter memperbarui daftar lokasi yang cocok.
- Pin lokasi menggunakan koordinat yang disimpan.
- Lokasi tanpa koordinat tetap dapat tampil pada daftar, tetapi tidak dipetakan.
- Informasi lokasi yang tidak tersedia ditampilkan sebagai tidak tersedia, bukan dikarang.

**Referensi layar prototype**

| | |
|---|---|
| ![Lokasi drop-box dan pengepul](screens/tamu-lokasi.jpg)<br>Lokasi drop-box dan pengepul |  |


### FR-06 — Setoran dan riwayat

- Penyetor dapat melihat tab Setoran, Jemput, dan Riwayat.
- Riwayat menampilkan tanggal, lokasi/metode, material, berat, poin, dan status sesuai data.
- Detail setoran menampilkan status dan timeline.
- Ringkasan saldo poin serta progress level ditampilkan.
- Setoran drop-box dicatat oleh petugas/Admin/Pengepul yang berwenang; tidak ada input setoran mandiri yang langsung mengkredit poin tanpa verifikasi.
- Setoran hanya menghasilkan poin setelah status verifikasi/selesai yang ditetapkan.

**Status setoran:** Diajukan, Diterima, Perjalanan, Timbang, Selesai, Ditolak, sesuai konteks proses yang ditampilkan.

**Acceptance criteria:**

- Setoran belum terverifikasi tidak menambah saldo poin.
- Berat aktual dan material menjadi dasar perhitungan poin.
- Perubahan status tercatat dalam timeline.
- Setoran yang telah selesai tidak dapat diubah oleh role biasa.

**Referensi layar prototype**

| | |
|---|---|
| ![Setoran saya: tab Setoran](screens/penyetor-setoran.jpg)<br>Setoran saya: tab Setoran | ![Tab Jemput](screens/penyetor-setoran-jemput.jpg)<br>Tab Jemput |
| ![Tab Riwayat](screens/penyetor-setoran-riwayat.jpg)<br>Tab Riwayat |  |


### FR-07 — Pengajuan jemput

Form berisi:

- Material (PET, HDPE, PP, Kaca, Aluminium).
- Estimasi berat (kg), minimum 2 kg.
- Alamat penjemputan.
- Tanggal dan waktu yang diinginkan.
- Catatan untuk petugas (opsional).
- Foto kemasan.
- Informasi bahwa jadwal dikonfirmasi oleh Pengepul.

Pengepul dapat menerima, menolak, atau menandai selesai sesuai status.

**Validasi:**

- Material wajib dipilih.
- Berat harus angka positif dan minimum 2 kg.
- Alamat wajib diisi.
- Tanggal/waktu tidak boleh berada di masa lalu.
- Foto harus berupa file gambar yang didukung.
- Catatan bersifat opsional.

**Acceptance criteria:**

- Permintaan berhasil disimpan dengan status Menunggu.
- Penyetor dapat melihat status terbaru.
- Pengepul hanya dapat merespons permintaan yang tersedia/ditugaskan kepada mereka.
- Penolakan menyimpan status dan tidak menghasilkan poin.
- Penyelesaian harus disertai berat aktual dan material yang diterima.

**Referensi layar prototype**

| | |
|---|---|
| ![Form Ajukan jemput](screens/penyetor-ajukan-jemput.jpg)<br>Form Ajukan jemput |  |


### FR-08 — Poin, level, dan badge

- Poin diberikan berdasarkan setoran terverifikasi.
- Perhitungan: berat aktual (kg) × tarif poin material.
- Pembulatan hasil poin ke bilangan bulat terdekat.
- Admin dapat mengubah tarif poin per material.
- Tarif yang berlaku saat transaksi disimpan sebagai snapshot agar transaksi lama tidak berubah ketika tarif diperbarui.
- Level ditentukan dari total poin lifetime yang diperoleh, bukan saldo setelah penukaran.
- Dashboard menampilkan saldo, total poin yang pernah diperoleh, level, dan progress.

**Tarif awal:**
| Material | Poin/kg |
|---|---:|
| PET | 10 |
| HDPE | 12 |
| PP | 8 |
| Kaca | 6 |
| Aluminium | 20 |

**Level:**
| Level | Total poin lifetime |
|---|---:|
| Level 1 | 0–499 |
| Level 2 | 500–1.499 |
| Level 3 | 1.500–3.999 |
| Level 4 | 4.000+ |

**Acceptance criteria:**

- Poin hanya dikreditkan sekali per setoran yang terverifikasi.
- Perhitungan memakai material, berat aktual, dan tarif snapshot transaksi.
- Saldo tidak dapat negatif.
- Penukaran/donasi mengurangi saldo, tetapi tidak menurunkan level lifetime.
- Riwayat poin menampilkan kredit dan debit dengan sumber transaksi.

### FR-09 — Katalog hadiah dan penukaran

- Kategori: Semua, Voucher, Produk, Donasi.
- Item menampilkan nama, deskripsi, kebutuhan poin, stok/ketersediaan, dan detail syarat jika ada.
- Penukaran hanya dapat dilakukan jika saldo poin cukup dan item tersedia.
- Transaksi penukaran mengurangi saldo poin dan stok item secara atomik.
- Penukaran menghasilkan record reward/voucher di akun pengguna.
- Penukaran voucher mencatat status: Belum digunakan, Digunakan, Kedaluwarsa.
- Voucher menampilkan kode, nama reward, masa berlaku, dan ketentuan bila data tersebut tersedia.

**Acceptance criteria:**

- Penukaran gagal tanpa mengubah saldo/stok bila saldo tidak cukup atau stok habis.
- Dua transaksi bersamaan tidak boleh membuat stok negatif.
- Penukaran berhasil tercatat di riwayat poin dan Voucher Saya.
- Reward produk yang memerlukan pengambilan/pengiriman hanya menampilkan mekanisme yang disediakan dalam detail reward; tidak membangun layanan logistik baru.

**Referensi layar prototype**

| | |
|---|---|
| ![Katalog hadiah](screens/penyetor-tukar-poin.jpg)<br>Katalog hadiah |  |


### FR-10 — Donasi poin

- Katalog menampilkan program donasi yang aktif.
- Pengguna memilih program dan jumlah poin.
- Sistem memvalidasi jumlah positif, saldo cukup, dan program masih aktif.
- Donasi mengurangi saldo dan membuat catatan transaksi.
- Riwayat donasi dapat dilihat melalui riwayat poin/akun.

**Acceptance criteria:**

- Donasi tidak dapat melebihi saldo.
- Donasi tidak dapat dilakukan ke program nonaktif.
- Donasi yang berhasil tidak dapat dibatalkan oleh pengguna.

**Referensi layar prototype**

| | |
|---|---|
| ![Donasi (filter Donasi di katalog)](screens/penyetor-donasi.jpg)<br>Donasi (filter Donasi di katalog) |  |


### FR-11 — Akun Penyetor

Menampilkan:

- Profil pengguna dan level.
- Saldo poin dan total poin diperoleh.
- Ringkasan reward/voucher.
- Riwayat setoran.
- Voucher Saya.
- Riwayat poin.
- Donasi poin.
- Level dan badge.
- Edit profil.
- Bantuan/kontak.
- Keluar.

Edit profil memungkinkan pengguna memperbarui field profil yang tersedia. Email tetap menjadi identitas login; perubahan email memerlukan validasi ulang. Pengguna tidak dapat mengubah saldo, level, atau riwayat transaksi.

**Referensi layar prototype**

| | |
|---|---|
| ![Akun Penyetor](screens/penyetor-akun.jpg)<br>Akun Penyetor |  |


### FR-12 — Edukasi

- Daftar artikel.
- Filter: Semua, Pemilahan, Daur ulang, Poin.
- Artikel memiliki judul, topik, gambar bila tersedia, ringkasan, isi, dan status publikasi.
- Artikel Draft hanya dapat dilihat oleh Admin.
- Artikel Published dapat dibaca pengunjung.
- Admin dapat menambah, mengedit, publish/draft, dan menghapus artikel.

**Acceptance criteria:**

- Artikel yang belum dipublish tidak tersedia di halaman publik.
- Filter topik berfungsi.
- Artikel dapat dibuka dari daftar dan kembali ke daftar.

**Referensi layar prototype**

| | |
|---|---|
| ![Edukasi](screens/tamu-edukasi.jpg)<br>Edukasi |  |


### FR-13 — Dampak publik

- Menampilkan statistik agregat kemasan terkumpul, penyetor aktif, drop-box aktif, dan statistik dampak yang disediakan sistem.
- Menampilkan grafik berat/volume setoran per bulan.
- Menampilkan komposisi material.
- Data statistik menggunakan transaksi terverifikasi.
- Grafik dan statistik mengikuti filter/periode yang tersedia pada UI.

**Acceptance criteria:**

- Statistik tidak menghitung setoran pending/ditolak.
- Komposisi material dihitung dari basis data pada periode yang ditampilkan.
- Data kosong menampilkan nilai nol/empty state.

**Referensi layar prototype**

| | |
|---|---|
| ![Dampak publik](screens/tamu-dampak.jpg)<br>Dampak publik |  |


### FR-14 — Mitra Brand publik

- Menampilkan daftar brand mitra aktif.
- Kartu mitra menampilkan logo/nama dan informasi program take-back/reward yang tersedia.
- Pengunjung dapat membuka detail informasi mitra jika disediakan.

**Referensi layar prototype**

| | |
|---|---|
| ![Mitra Brand](screens/tamu-mitra.jpg)<br>Mitra Brand |  |


### FR-15 — Chatbot FAQ

- Widget chat tersedia pada halaman yang menampilkan tombol bantuan.
- Quick prompts: Cara setor kemasan, Botol bisa didaur ulang?, Cara tukar poin, Ajukan jemput.
- Pengguna dapat mengirim pertanyaan teks.
- Bot menjawab pertanyaan umum tentang layanan dan edukasi.
- Bot menampilkan disclaimer bahwa jawaban AI dapat keliru; status penerimaan resmi merujuk ke Indeks Produk.
- Chatbot tidak mengakses data akun pribadi, transaksi, saldo, atau data mitra yang bersifat privat.

**Acceptance criteria:**

- Pertanyaan kosong tidak dikirim.
- Jika layanan chatbot gagal, tampilkan pesan gagal dan opsi mencoba kembali.
- Jawaban tidak boleh menyatakan status kemasan resmi jika tidak didukung katalog.

**Referensi layar prototype**

| | |
|---|---|
| ![Chatbot FAQ](screens/chatbot.jpg)<br>Chatbot FAQ |  |


### FR-16 — Dashboard Pengepul: Permintaan

- KPI: permintaan menunggu, dijadwalkan, selesai, ditolak, dan estimasi berat sesuai data.
- Daftar permintaan berisi lokasi/titik, jarak bila tersedia, material, berat estimasi, jadwal, alamat, foto, dan status.
- Aksi Terima dan Tolak untuk status Menunggu.
- Aksi Tandai selesai untuk status Dijadwalkan.
- Saat menyelesaikan, Pengepul memasukkan berat aktual/material yang diterima.
- Riwayat permintaan tersedia.

**Acceptance criteria:**

- Status hanya dapat berpindah sesuai urutan yang diizinkan.
- Permintaan ditolak tidak dapat diselesaikan.
- Permintaan selesai memiliki data aktual yang diperlukan untuk verifikasi poin.

**Referensi layar prototype**

| | |
|---|---|
| ![Pengepul: Permintaan](screens/pengepul-permintaan.jpg)<br>Pengepul: Permintaan |  |


### FR-17 — Dashboard Pengepul: Pengolahan

- Menampilkan ringkasan batch berjalan, batch siap jual, total berat, dan tahap.
- Batch berisi ID, material, berat, tanggal, tahap, dan progress.
- Pengepul dapat menambahkan batch dengan material dan berat.
- Pengepul dapat melanjutkan batch ke tahap berikutnya.
- Tahap batch: Diterima → Pencucian → Pencacahan → Pelletizing → Siap jual.
- Batch siap jual tercermin pada stok.

**Acceptance criteria:**

- Batch harus memiliki material dan berat valid.
- Tahap tidak dapat dilewati atau dimundurkan tanpa kewenangan Admin.
- Batch yang mencapai Siap jual menambah stok material siap jual.
- Berat batch harus lebih besar dari nol.

**Referensi layar prototype**

| | |
|---|---|
| ![Pengepul: Pengolahan](screens/pengepul-pengolahan.jpg)<br>Pengepul: Pengolahan |  |


### FR-18 — Dashboard Pengepul: Stok dan Akun

**Stok:** tabel material, berat, dan status stok siap jual. Data stok berasal dari batch selesai proses.

**Akun:** profil usaha, penanggung jawab, nomor HP, email, alamat gudang, area operasi, material yang dikumpulkan, simpan perubahan, ringkasan jemput selesai/berat terkumpul, riwayat setoran, pengaturan, dan keluar.

**Acceptance criteria:**

- Pengepul hanya mengubah profil usaha miliknya.
- Data stok konsisten dengan batch yang siap jual.
- Perubahan profil tervalidasi dan tersimpan.

**Referensi layar prototype**

| | |
|---|---|
| ![Pengepul: Stok](screens/pengepul-stok.jpg)<br>Pengepul: Stok | ![Pengepul: Akun](screens/pengepul-akun.jpg)<br>Pengepul: Akun |


### FR-19 — Dashboard Brand

**Dashboard:** KPI kemasan diterima, berat terkumpul, voucher ditukar, penyetor aktif; voucher aktif; komposisi material.

**Voucher:** daftar nama voucher, poin, stok, status; tambah voucher dengan nama, poin, stok; aktifkan/nonaktifkan.

**Penukaran:** daftar penukaran voucher, pengguna, tanggal, status; aksi tandai digunakan.

**Statistik:** komposisi material dalam persentase dan metrik program yang ditampilkan.

**Profil:** nama brand, email, website, dan simpan perubahan.

**Acceptance criteria:**

- Brand hanya mengelola voucher dan melihat penukaran miliknya.
- Voucher memiliki poin yang valid dan stok nonnegatif.
- Voucher nonaktif tidak dapat ditukarkan.
- Voucher yang sudah digunakan tidak dapat ditandai digunakan kembali.
- Statistik hanya memuat transaksi terkait brand.

**Referensi layar prototype**

| | |
|---|---|
| ![Brand: Dashboard](screens/brand-dashboard.jpg)<br>Brand: Dashboard | ![Brand: Voucher](screens/brand-voucher.jpg)<br>Brand: Voucher |
| ![Brand: Penukaran](screens/brand-penukaran.jpg)<br>Brand: Penukaran | ![Brand: Statistik](screens/brand-statistik.jpg)<br>Brand: Statistik |
| ![Brand: Profil](screens/brand-profil.jpg)<br>Brand: Profil |  |


### FR-20 — Dashboard Admin

**Dashboard:** KPI pengguna aktif, total setoran, berat terkumpul, poin ditukar; setoran terbaru; ringkasan mitra pengepul; stok hadiah.

**Konten:** daftar artikel, judul, topik, status Draft/Published; tambah, edit, publish/draft, hapus.

**Lokasi:** peta; tambah titik dengan nama, alamat/patokan, material diterima, jam operasional/jam tutup, koordinat pin; daftar titik; aktif/nonaktif dan hapus.

**Poin:** tarif poin per kg untuk PET, HDPE, PP, Kaca, Aluminium; simpan aturan.

**Mitra:** daftar pengepul, material, status pengajuan; setujui atau tolak.

**Laporan:** periode Bulan ini, 3 bulan terakhir, Tahun ini; tabel material, berat, poin keluar; unduh laporan.

**Acceptance criteria:**

- Admin dapat mengelola seluruh data pada modul yang menjadi kewenangannya.
- Perubahan tarif poin berlaku untuk setoran baru saja.
- Lokasi nonaktif tidak ditampilkan sebagai titik aktif kepada pengguna.
- Artikel Draft tidak terlihat publik.
- Pengajuan mitra yang sudah diputuskan tidak dapat disetujui/ditolak ulang.
- Laporan sesuai periode dan hanya menghitung transaksi valid.

**Referensi layar prototype**

| | |
|---|---|
| ![Admin: Dashboard](screens/admin-dashboard.jpg)<br>Admin: Dashboard | ![Admin: Konten](screens/admin-konten.jpg)<br>Admin: Konten |
| ![Admin: Lokasi](screens/admin-lokasi.jpg)<br>Admin: Lokasi | ![Admin: Poin](screens/admin-poin.jpg)<br>Admin: Poin |
| ![Admin: Mitra](screens/admin-mitra.jpg)<br>Admin: Mitra | ![Admin: Laporan](screens/admin-laporan.jpg)<br>Admin: Laporan |


## 8. Aturan Bisnis Final

| ID    | Aturan                                                                                              |
| ----- | --------------------------------------------------------------------------------------------------- |
| BR-01 | Material yang didukung: PET, HDPE, PP, Kaca, Aluminium.                                             |
| BR-02 | Penjemputan memiliki minimum berat 2 kg.                                                            |
| BR-03 | Poin dihitung dari berat aktual setoran terverifikasi, bukan estimasi berat permintaan.             |
| BR-04 | Tarif awal poin/kg: PET 10, HDPE 12, PP 8, Kaca 6, Aluminium 20.                                    |
| BR-05 | Poin hasil perhitungan dibulatkan ke bilangan bulat terdekat.                                       |
| BR-06 | Admin dapat mengubah tarif; transaksi lama memakai tarif yang disimpan pada transaksi.              |
| BR-07 | Level memakai total poin lifetime: L1 0–499, L2 500–1.499, L3 1.500–3.999, L4 4.000+.               |
| BR-08 | Penukaran dan donasi mengurangi saldo, bukan total poin lifetime.                                   |
| BR-09 | Poin hanya diberikan satu kali untuk setoran yang telah diverifikasi/selesai.                       |
| BR-10 | Pengepul/Brand harus disetujui Admin sebelum dashboard mitra aktif.                                 |
| BR-11 | Pengajuan kemitraan menampilkan estimasi verifikasi 1–3 hari kerja.                                 |
| BR-12 | NIB diwajibkan pada pengajuan Pengepul/Brand.                                                       |
| BR-13 | Link reset kata sandi berlaku 15 menit dan sekali pakai.                                            |
| BR-14 | Kata sandi minimal 8 karakter; form reset menampilkan panduan huruf besar/kecil, angka, dan simbol. |
| BR-15 | Barcode bukan fitur aktif MVP.                                                                      |
| BR-16 | Artikel hanya tampil publik saat Published.                                                         |
| BR-17 | Lokasi drop-box yang nonaktif tidak tersedia sebagai lokasi setor aktif.                            |
| BR-18 | Batch proses mengikuti urutan: Diterima, Pencucian, Pencacahan, Pelletizing, Siap jual.             |
| BR-19 | Voucher memiliki stok; voucher nonaktif atau stok habis tidak dapat ditukar.                        |
| BR-20 | Data dampak dan laporan dihitung dari transaksi setoran yang valid/terverifikasi.                   |

## 9. Status dan Transisi

### 9.1 Pengajuan mitra

`Diajukan → Disetujui` atau `Diajukan → Ditolak`. Status terminal setelah keputusan.

### 9.2 Permintaan jemput

`Menunggu → Dijadwalkan → Selesai` atau `Menunggu → Ditolak`.

- Menunggu: menanti respons Pengepul.
- Dijadwalkan: diterima untuk penjemputan.
- Selesai: material telah diterima, berat aktual dicatat, dan transaksi siap diverifikasi.
- Ditolak: permintaan tidak dilanjutkan.

### 9.3 Setoran

`Diajukan → Diterima → Perjalanan (untuk jemput) → Timbang → Selesai` sesuai jalur transaksi. Drop-box dapat menggunakan jalur penerimaan dan penimbangan tanpa status Perjalanan. Status Ditolak dapat digunakan ketika setoran tidak diterima.

### 9.4 Batch pengolahan

`Diterima → Pencucian → Pencacahan → Pelletizing → Siap jual`. Transisi dilakukan satu tahap per aksi.

### 9.5 Voucher

- Voucher brand: Aktif/Nonaktif.
- Voucher pengguna: Belum digunakan/Digunakan/Kedaluwarsa.
- Penukaran: tercatat setelah transaksi sukses.

### 9.6 Artikel

Draft/Published.

### 9.7 Lokasi

Aktif/Nonaktif.

## 10. Kebutuhan Nonfungsional

### 10.1 Usability dan aksesibilitas

- Bahasa UI Bahasa Indonesia.
- Layout responsif untuk desktop, tablet, dan ponsel.
- Form menampilkan label, validasi, dan pesan kesalahan dekat field.
- Navigasi utama dan navigasi role konsisten.
- Tabel memiliki tampilan yang dapat digunakan pada layar sempit.
- Kontras teks dan kontrol harus dapat dibaca; input dan tombol memiliki label yang jelas.

### 10.2 Performance

- Target waktu respons halaman utama dan halaman data umum: ≤3 detik pada lingkungan uji yang disepakati dengan data uji normal.
- Proses scan dan chatbot dapat memiliki waktu proses lebih panjang dan harus menampilkan loading, timeout, dan error state.
- Pagination digunakan pada tabel/list yang memiliki jumlah record besar.

### 10.3 Reliability

- Kegagalan menyimpan transaksi tidak boleh menghasilkan saldo, stok, atau status parsial.
- Operasi penukaran poin, pengurangan stok, dan pencatatan transaksi dilakukan dalam satu transaksi database.
- Data setoran dan poin harus konsisten.

### 10.4 Security dan privacy

- Password disimpan dalam bentuk hash, tidak pernah plaintext.
- Gunakan validasi server-side untuk seluruh input.
- Proteksi terhadap akses lintas role, CSRF pada form, SQL injection, XSS, dan upload file berbahaya.
- Dokumen NIB dan foto setoran tidak dapat diakses publik melalui URL tanpa otorisasi.
- Batasi tipe dan ukuran file upload; simpan nama file internal yang tidak mengandung input bebas.
- Session/token reset memiliki masa berlaku dan invalidasi.
- Data pribadi hanya digunakan untuk kebutuhan layanan dan ditampilkan sesuai role.
- Catat perubahan administratif penting (tarif poin, status mitra, lokasi, transaksi yang dikoreksi) dalam audit log.

### 10.5 Availability dan backup

- Aplikasi harus memiliki mekanisme backup database terjadwal dan prosedur restore yang diuji.
- Error layanan eksternal (peta, AI, email) tidak boleh menyebabkan data transaksi utama hilang.

## 11. Keputusan Teknis Final

Keputusan berikut menjadi baseline implementasi MVP:

| Area       | Keputusan                                                                              |
| ---------- | -------------------------------------------------------------------------------------- |
| Platform   | Web responsif; bukan aplikasi native                                                   |
| Backend    | Python Flask, struktur modular dengan Blueprint                                        |
| Database   | SQLite dengan SQLAlchemy ORM                                                           |
| Frontend   | HTML, CSS, Bootstrap, Jinja2 template                                                  |
| API        | REST JSON di prefix `/api/v1` untuk fungsi yang membutuhkan API                        |
| Map        | Leaflet dengan OpenStreetMap                                                           |
| Scan foto  | Pemrosesan foto melalui layanan/model AI eksternal; fitur foto saja                    |
| Barcode    | UI “segera hadir”; tidak diimplementasikan sebagai fungsi scan                         |
| Chatbot    | Layanan LLM eksternal untuk FAQ; tidak mengakses data privat/transaksi                 |
| Email      | SMTP untuk email autentikasi/reset dan komunikasi yang memang diperlukan               |
| File       | File foto/NIB disimpan di storage file, bukan blob utama database                      |
| Password   | Hash Werkzeug PBKDF2                                                                   |
| Timezone   | Asia/Jakarta untuk waktu layanan dan tampilan tanggal                                  |
| Currency   | Tidak ada transaksi uang di MVP; nilai rupiah hanya jika menjadi teks informasi reward |
| Deployment | Aplikasi web pada environment server; environment dev/test/prod dipisahkan             |

### 11.1 Prinsip implementasi

- Modul backend dipisah per domain: Auth, User, Catalog, Scan, Location, Deposit, Points, Reward, Donation, Education, Collector, Brand, Admin, Report, FAQ.
- Template layout dan komponen UI digunakan kembali.
- API dan form memiliki validasi server-side.
- Tidak menyimpan data transaksi utama hanya pada browser/local storage.
- Data contoh prototype diganti dengan data database; data contoh tidak menjadi nilai produksi.

## 12. Data Requirements dan Model Data

Model berikut adalah entitas minimum untuk mendukung scope yang telah ditetapkan.

| Entitas              | Data utama                                                                                                             | Relasi/tujuan                |
| -------------------- | ---------------------------------------------------------------------------------------------------------------------- | ---------------------------- |
| User                 | id, nama, email, password_hash, role, status, created_at                                                               | akun semua role              |
| PartnerApplication   | user_id, jenis mitra, nama usaha, penanggung jawab, kontak, alamat, NIB file, status, review                           | pengajuan mitra              |
| CollectorProfile     | user_id, alamat gudang, area operasi, material, profil usaha                                                           | profil Pengepul              |
| BrandProfile         | user_id, nama brand, email, website                                                                                    | profil Brand                 |
| Product              | nama, brand/produsen, kategori, material, recycle_status, instruksi, status                                            | indeks produk                |
| ScanRecord           | user_id, image_path, result, material, status, created_at                                                              | riwayat scan bila dibutuhkan |
| Location             | nama, alamat, lat, lng, material diterima, jam, status, tipe                                                           | drop-box/pengepul            |
| PickupRequest        | user_id, collector_id, material, estimated_weight, actual_weight, address, requested_at, note, image, status           | jemput                       |
| Deposit              | user_id, collector_id/location_id, source, material, actual_weight, verified_status, points, rate_snapshot, created_at | setoran dan poin             |
| DepositStatusHistory | deposit/request_id, status, actor, timestamp, note                                                                     | timeline                     |
| PointLedger          | user_id, transaction_type, reference_id, credit, debit, balance_snapshot, created_at                                   | sumber saldo dan riwayat     |
| Reward               | brand_id, nama, jenis, point_cost, stock, active, terms, expiry                                                        | katalog hadiah               |
| Redemption           | user_id, reward_id, point_cost, voucher_code, status, redeemed_at, expiry                                              | penukaran                    |
| DonationProgram      | nama, deskripsi, beneficiary, active                                                                                   | program donasi               |
| Donation             | user_id, program_id, points, created_at                                                                                | donasi poin                  |
| Article              | title, topic, content, image, status, published_at, author_id                                                          | edukasi                      |
| ProcessingBatch      | collector_id, batch_code, material, weight, stage, created_at, updated_at                                              | batch proses                 |
| ReadyStock           | collector_id, material, weight, batch_id, status                                                                       | stok siap jual               |
| VoucherUsage         | redemption_id, brand_id, used_at, used_by                                                                              | penggunaan voucher brand     |
| AuditLog             | actor_id, action, entity, entity_id, before/after, timestamp                                                           | audit perubahan              |

### 12.1 Integritas data

- Email unik.
- Foreign key digunakan untuk relasi.
- Berat disimpan dengan presisi desimal; tidak menggunakan floating point untuk perhitungan akuntansi poin.
- Tarif poin dan biaya poin reward disimpan sebagai integer.
- PointLedger adalah catatan transaksi; saldo diturunkan dari ledger atau disimpan sebagai cache yang konsisten.
- Transaksi setoran, ledger poin, redemption, stok, dan donasi menggunakan atomic database transaction.
- Record transaksi tidak dihapus permanen melalui UI biasa; koreksi dilakukan dengan status/record koreksi dan audit.

## 13. API Requirements

API menggunakan JSON, autentikasi/session yang sesuai, validasi request, serta response error konsisten. Prefix `/api/v1`.

### 13.1 Auth

| Method | Endpoint                   | Fungsi                   |
| ------ | -------------------------- | ------------------------ |
| POST   | `/auth/register`           | Registrasi Penyetor      |
| POST   | `/auth/login`              | Login                    |
| POST   | `/auth/logout`             | Logout                   |
| POST   | `/auth/forgot-password`    | Permintaan reset         |
| POST   | `/auth/reset-password`     | Reset dengan token       |
| POST   | `/partner-applications`    | Pengajuan Pengepul/Brand |
| GET    | `/partner-applications/me` | Status pengajuan         |

### 13.2 Public data

| Method | Endpoint          | Fungsi                                    |
| ------ | ----------------- | ----------------------------------------- |
| GET    | `/products`       | Daftar/filter produk                      |
| GET    | `/products/{id}`  | Detail produk                             |
| POST   | `/scans/photo`    | Identifikasi foto                         |
| GET    | `/locations`      | Daftar/peta lokasi dengan filter material |
| GET    | `/locations/{id}` | Detail lokasi                             |
| GET    | `/articles`       | Artikel Published                         |
| GET    | `/articles/{id}`  | Detail artikel                            |
| GET    | `/impact`         | Statistik dampak agregat                  |
| GET    | `/brands`         | Daftar mitra publik                       |
| POST   | `/faq/chat`       | Pertanyaan chatbot FAQ                    |

### 13.3 Penyetor

| Method | Endpoint                | Fungsi                       |
| ------ | ----------------------- | ---------------------------- |
| GET    | `/me`                   | Profil                       |
| PATCH  | `/me`                   | Perbarui profil              |
| GET    | `/me/points`            | Saldo, level, progress       |
| GET    | `/me/points/ledger`     | Riwayat poin                 |
| GET    | `/me/deposits`          | Riwayat setoran              |
| POST   | `/pickup-requests`      | Ajukan jemput                |
| GET    | `/pickup-requests`      | Daftar permintaan milik user |
| GET    | `/pickup-requests/{id}` | Detail/status/timeline       |
| GET    | `/rewards`              | Katalog reward               |
| POST   | `/redemptions`          | Tukar reward                 |
| GET    | `/me/redemptions`       | Voucher/reward saya          |
| GET    | `/donation-programs`    | Program donasi aktif         |
| POST   | `/donations`            | Donasi poin                  |

### 13.4 Pengepul

| Method    | Endpoint                        | Fungsi                          |
| --------- | ------------------------------- | ------------------------------- |
| GET       | `/collector/requests`           | Permintaan yang dapat ditangani |
| PATCH     | `/collector/requests/{id}`      | Terima/tolak/selesai            |
| POST      | `/collector/deposits`           | Catat/verifikasi setoran aktual |
| GET       | `/collector/batches`            | Daftar batch                    |
| POST      | `/collector/batches`            | Tambah batch                    |
| PATCH     | `/collector/batches/{id}/stage` | Perbarui tahap                  |
| GET       | `/collector/stock`              | Stok siap jual                  |
| GET/PATCH | `/collector/profile`            | Profil Pengepul                 |

### 13.5 Brand

| Method    | Endpoint                      | Fungsi                      |
| --------- | ----------------------------- | --------------------------- |
| GET       | `/brand/dashboard`            | KPI brand                   |
| GET/POST  | `/brand/rewards`              | Daftar/tambah voucher       |
| PATCH     | `/brand/rewards/{id}`         | Edit/aktif/nonaktif voucher |
| GET       | `/brand/redemptions`          | Daftar penukaran            |
| PATCH     | `/brand/redemptions/{id}/use` | Tandai digunakan            |
| GET       | `/brand/statistics`           | Statistik                   |
| GET/PATCH | `/brand/profile`              | Profil                      |

### 13.6 Admin

| Method       | Endpoint                           | Fungsi                   |
| ------------ | ---------------------------------- | ------------------------ |
| GET          | `/admin/dashboard`                 | KPI dan ringkasan        |
| GET/POST     | `/admin/articles`                  | Daftar/tambah artikel    |
| PATCH/DELETE | `/admin/articles/{id}`             | Edit/hapus artikel       |
| GET/POST     | `/admin/locations`                 | Daftar/tambah lokasi     |
| PATCH/DELETE | `/admin/locations/{id}`            | Edit/status/hapus lokasi |
| GET/PATCH    | `/admin/point-rates`               | Tarif poin               |
| GET          | `/admin/partner-applications`      | Pengajuan mitra          |
| PATCH        | `/admin/partner-applications/{id}` | Setujui/tolak            |
| GET          | `/admin/reports`                   | Laporan sesuai periode   |
| GET          | `/admin/reports/export`            | Unduh laporan            |

API di atas adalah kontrak baseline untuk implementasi; payload, pagination, dan format error harus mengikuti standar internal proyek dan didokumentasikan sebelum integrasi frontend-backend.

## 14. Validasi, Error Handling, dan Edge Cases

| Kondisi                               | Perilaku sistem                                                     |
| ------------------------------------- | ------------------------------------------------------------------- |
| Email tidak valid/duplikat            | Tolak dan beri pesan di field email                                 |
| Password/konfirmasi berbeda           | Tolak registrasi/reset                                              |
| Login salah                           | Pesan kredensial tidak valid tanpa membocorkan keberadaan akun      |
| Token reset expired/invalid           | Tolak dan sediakan permintaan link baru                             |
| NIB tidak sesuai tipe/ukuran file     | Tolak upload dan jelaskan file yang diterima                        |
| Pengajuan mitra belum disetujui       | Blok akses dashboard mitra                                          |
| Foto scan gagal/format tidak didukung | Tampilkan error dan opsi unggah ulang                               |
| Scan tidak yakin                      | Tampilkan hasil tidak meyakinkan; arahkan ke indeks/manual          |
| Lokasi tanpa koordinat                | Tetap tampil di list, tidak ada marker peta                         |
| Pickup di bawah 2 kg                  | Validasi gagal sebelum submit                                       |
| Tanggal pickup di masa lalu           | Validasi gagal                                                      |
| Pengepul menolak request              | Status Ditolak, tanpa kredit poin                                   |
| Setoran belum diverifikasi            | Tidak menambah poin                                                 |
| Saldo poin kurang                     | Redemption/donation ditolak, saldo tetap                            |
| Reward nonaktif/stok habis            | Tidak dapat ditukar                                                 |
| Voucher digunakan lebih dari sekali   | Aksi kedua ditolak                                                  |
| Donasi program nonaktif               | Transaksi ditolak                                                   |
| Tahap batch invalid                   | Transisi ditolak                                                    |
| Artikel Draft diakses publik          | 404/akses ditolak                                                   |
| Admin mengubah tarif                  | Tarif baru untuk transaksi baru; snapshot lama tetap                |
| API eksternal timeout                 | Pesan kegagalan, retry bila sesuai; transaksi internal tidak hilang |
| Simpan gagal                          | Tidak ada perubahan parsial; pengguna dapat mencoba lagi            |

## 15. Acceptance Criteria Umum

- Seluruh halaman yang masuk scope dapat diakses melalui navigasi sesuai role.
- Fitur CRUD yang tercantum dapat menyimpan, membaca, mengubah, dan menghapus data sesuai hak akses.
- Form memiliki validasi client-side dan server-side.
- Semua status transaksi mengikuti transition rules.
- Data statistik dihitung dari data sistem yang sah, bukan data demo.
- Setoran, poin, reward, voucher, donasi, batch, stok, dan status memiliki konsistensi relasi.
- Akses langsung ke endpoint tanpa hak akses ditolak.
- Halaman responsif dan tidak memiliki horizontal overflow yang mengganggu pada ukuran mobile.
- Loading, empty state, success, error, dan confirmation state tersedia untuk operasi utama.
- Tidak ada fitur di luar scope yang diaktifkan tanpa perubahan PRD/change request.

## 16. Skenario Pengujian MVP

### 16.1 Auth

- Registrasi valid.
- Email duplikat.
- Email invalid.
- Password tidak cocok dengan konfirmasi.
- Login valid dan invalid.
- Forgot/reset password valid, token expired, token reused.
- Pengajuan mitra dan akses sebelum/ sesudah approval.

### 16.2 Katalog/Scan/Lokasi

- Filter dan search produk.
- Status produk dan detail.
- Scan foto valid, file invalid, scan gagal, hasil confidence rendah.
- Barcode tab tidak mengaktifkan scanner.
- Filter lokasi material, lokasi aktif/nonaktif, lokasi tanpa koordinat.

### 16.3 Setoran/Jemput/Poin

- Request jemput valid dan di bawah minimum.
- Request tanggal lampau.
- Accept, reject, complete.
- Berat aktual berbeda dari estimasi.
- Poin terhitung sesuai rate snapshot.
- Setoran belum diverifikasi tidak memperoleh poin.
- Setoran tidak dikreditkan dua kali.
- Update rate tidak mengubah transaksi lama.
- Level dihitung dari total poin lifetime.

### 16.4 Reward/Donasi

- Saldo cukup/tidak cukup.
- Stok tersedia/habis.
- Voucher aktif/nonaktif.
- Redemption berhasil dan ledger/stok berubah konsisten.
- Voucher digunakan dan aksi penggunaan ulang ditolak.
- Donasi valid, saldo kurang, program nonaktif.

### 16.5 Pengepul/Brand/Admin

- Batch tahap berurutan dan transisi invalid.
- Batch siap jual masuk stok.
- Pengepul tidak mengakses data Pengepul lain.
- Brand hanya mengelola reward miliknya.
- Admin CRUD artikel dan status publikasi.
- Admin CRUD lokasi dan status.
- Admin update tarif poin.
- Admin review mitra.
- Laporan filter periode dan export.

### 16.6 Security/Performance

- Role access control pada UI dan API.
- Upload file validasi.
- XSS/CSRF/SQL injection test dasar.
- Page load target.
- Error external provider.
- Backup/restore database.

## 17. Data, Konten, dan Seed

- Seed development boleh berisi data demo untuk produk, lokasi, artikel, brand, reward, dan akun uji.
- Seed/demo tidak boleh otomatis dipakai sebagai data produksi.
- Data produksi pertama dimasukkan melalui Admin atau proses import yang tervalidasi.
- Tarif poin awal mengikuti tabel pada BR-04.
- Daftar material dan kategori produk mengikuti enum/konfigurasi yang disepakati dalam PRD.
- Data contoh statistik prototype (misalnya komposisi persentase atau angka KPI) tidak menjadi nilai hard-coded produksi.

## 18. Deliverables Pengembangan

1. Aplikasi web responsif dengan halaman publik dan portal role.
2. Source code frontend/backend.
3. Database schema dan migration/initialization.
4. API documentation.
5. Admin bootstrap account procedure.
6. Seed data development.
7. Automated test untuk aturan bisnis utama.
8. Dokumentasi setup development dan deployment.
9. Dokumentasi backup/restore.
10. Hasil pengujian dan daftar known issues sebelum rilis.

## 19. Definition of Done

Fitur dinyatakan selesai apabila:

- Requirement dan acceptance criteria terpenuhi.
- UI terhubung ke backend dan database (bukan sekadar simulasi).
- Validasi dan error state diuji.
- Hak akses diuji.
- Tidak ada transaksi ganda atau perubahan saldo/stok parsial.
- Data tampil benar pada desktop dan mobile.
- Test terkait lulus.
- Dokumentasi perubahan tersedia.

## 20. Change Control

Scope MVP ditetapkan oleh PRD ini. Penambahan fitur, perubahan aturan poin/level/status, integrasi baru, atau perubahan role harus dicatat sebagai change request dan disetujui sebelum dikerjakan. Prototype menjadi acuan UI; requirement dalam PRD ini menjadi acuan behavior produk untuk implementasi.

---

## Lampiran A — Konfirmasi scope dari prototype

| Area            | Scope final                                                 |
| --------------- | ----------------------------------------------------------- |
| Scan            | Foto kemasan aktif; barcode aktif                           |
| Material        | PET, HDPE, PP, Kaca, Aluminium                              |
| Kategori produk | Skincare, Makeup, Rambut, Tubuh                             |
| Topik edukasi   | Pemilahan, Daur ulang, Poin                                 |
| Reward          | Voucher, Produk, Donasi                                     |
| Pickup          | Minimum 2 kg, jadwal dikonfirmasi Pengepul                  |
| Batch           | Diterima → Pencucian → Pencacahan → Pelletizing → Siap jual |
| Admin           | Dashboard, Konten, Lokasi, Poin, Mitra, Laporan             |
| Brand           | Dashboard, Voucher, Penukaran, Statistik, Profil            |
| Pengepul        | Permintaan, Pengolahan, Stok, Akun                          |
| Penyetor        | Dashboard, Scan, Setoran/Jemput/Riwayat, Hadiah, Akun       |

## Lampiran B — Perbedaan prototype dan aplikasi produksi

Prototype memuat sejumlah data contoh, toast/alert, interaksi simulasi, atau placeholder. Implementasi produksi wajib mengganti data contoh dengan data persisten dan mengimplementasikan aksi yang tercantum dalam requirement. Tombol atau menu yang hanya berupa placeholder dan tidak termasuk scope aktif tetap tidak diimplementasikan sebagai fitur fungsional.

---

## 21. Fondasi Visual: Tipografi dan Palet Warna

**Sumber bagian ini:** PRD — Fondasi Visual Beauty Bank: Font dan Palet Warna (Versi 0.1, 4 Desember 2026). Bagian ini ditambahkan sebagai fondasi visual dan tidak mengubah ruang lingkup fitur, alur bisnis, maupun requirement fungsional pada bagian sebelumnya.

### 21.1 1. Prinsip desain

1. **Pink untuk aksi, hijau untuk makna.** Pink mengarahkan perhatian (tombol, status aktif). Hijau menandai hal positif atau ramah lingkungan (sukses, material, poin masuk).
2. **Hangat, bukan dingin.** Latar dan netral berwarna kemerahmudaan, bukan abu-abu murni.
3. **Satu aksen serif.** Font serif dipakai sangat jarang agar tetap istimewa.
4. **Terbaca dulu, cantik kemudian.** Jika dua tujuan bertabrakan, kontras dan keterbacaan menang.

### 21.2 2. Palet warna

#### 21.2.1 2.1 Warna inti dari tim

| Nama | Hex | Peran |
|---|---|---|
| Pink brand | `#FF7D99` | Warna utama: tombol primer, chip aktif, nav aktif, progress |
| Pink lembut | `#FFA2B6` | Pendamping gradasi dan tint (lihat catatan) |
| Hijau tua | `#3A6F43` | Teks logo, teks atau ikon hijau yang butuh kontras |
| Hijau daun | `#65A26F` | Fill hijau: pin peta, badge sukses, elemen dekoratif |
| Gradasi logo | `#FF7D99` → `#FFE3E9` | Kelopak logo (radial) |

**Catatan:** nilai `#FFA2B6C9` pada catatan awal adalah hex 8 digit: `#FFA2B6` dengan alpha `C9` (sekitar 79%). Untuk token, gunakan `#FFA2B6` dan terapkan transparansi hanya bila memang dibutuhkan.

#### 21.2.2 2.2 Skala pink (brand)

| Token | Hex | Penggunaan |
|---|---|---|
| `pink-50` | `#FFF7F8` | Latar halaman |
| `pink-100` | `#FFE3E9` | Ujung gradasi logo, tint besar |
| `pink-200` | `#FFC9D5` | Border aksen, tint sedang |
| `pink-300` | `#FFA2B6` | Pendamping gradasi |
| `pink-400` | `#FF7D99` | **Brand utama** (fill tombol, chip aktif) |
| `pink-500` | `#E85F7E` | Hover dan pressed ringan (fill) |
| `pink-600` | `#C93E5F` | **Teks dan link beraksen** (lolos kontras) |
| `pink-700` | `#A32D4A` | Pressed, teks di atas tint |
| `pink-900` | `#5A1428` | Teks gelap di atas tint pink |

#### 21.2.3 2.3 Skala hijau (alam / daur ulang)

| Token | Hex | Penggunaan |
|---|---|---|
| `green-50` | `#EEF6EF` | Latar tint sukses |
| `green-100` | `#D7EAD9` | Latar badge sukses |
| `green-300` | `#9CC9A3` | Border, ilustrasi |
| `green-500` | `#65A26F` | Fill hijau (bukan untuk teks kecil) |
| `green-700` | `#3A6F43` | Teks hijau, logo |
| `green-800` | `#2B5A33` | Teks status positif |
| `green-900` | `#1B3A21` | Teks sangat gelap |

#### 21.2.4 2.4 Netral hangat

| Token | Hex | Penggunaan |
|---|---|---|
| `paper` | `#FFFFFF` | Permukaan kartu, panel, input |
| `line` | `#F0DDE2` | Garis dan border |
| `ink` | `#241A1D` | Teks utama |
| `ink-muted` | `#7A6A6E` | Teks sekunder |
| `on-brand` | `#111111` | Teks di atas pink brand |

#### 21.2.5 2.5 Warna semantik

| Makna | Teks / ikon | Latar | Contoh |
|---|---|---|---|
| Sukses | `#2B5A33` | `#D7EAD9` | Terverifikasi, Bisa, Aktif |
| Perhatian | `#C93E5F` | `#FFE9EE` | Menunggu, Dengan syarat |
| Bahaya | `#B3263F` | `#FFE0E4` | Belum diterima, Habis, Ditolak |
| Informasi (usulan baru) | `#2F6F8F` | `#DDEFF7` | Catatan netral, tips |

#### 21.2.6 2.6 Gradasi

| Nama | Definisi | Dipakai di |
|---|---|---|
| Logo | Radial: `#FF7D99` pada 30% menuju `#FFE3E9` pada 100% | Kelopak logo |
| Brand | Linear 145°: `#FF7D99`, `#FFA2B6` 45%, `#FFE3E9` | Hero, header chatbot, avatar |
| Progress | Linear 90°: `#FF7D99` menuju `#E85F7E` | Progress bar |
| Eco (usulan) | Linear 135°: `#65A26F` menuju `#3A6F43` | Aksen hijau, badge pencapaian |

#### 21.2.7 2.7 Mode gelap

Nilai berikut dipakai di mockup dan menjadi acuan:

| Token | Terang | Gelap |
|---|---|---|
| Latar halaman | `#FFF7F8` | `#171012` |
| Permukaan | `#FFFFFF` | `#221819` |
| Garis | `#F0DDE2` | `#3D2D31` |
| Teks utama | `#241A1D` | `#F7EEF0` |
| Teks sekunder | `#7A6A6E` | `#B3A0A5` |
| Aksen | `#FF7D99` | `#FF8FA6` |
| Aksen gelap/hover | `#E85F7E` | `#FF6F8D` |
| Tint aksen | `#FFE9EE` | `#3A2228` |
| Latar section alternatif | `#FDEFF2` | `#2B1D20` |
| Hijau status | `#2B5A33` | `#9FD3A8` |

Aturan: di mode gelap, pink dan hijau dibuat lebih terang agar tetap terbaca; latar tetap hangat (cokelat kemerahan gelap), bukan hitam murni.

### 21.3 3. Aturan penggunaan warna

- **Fill tombol primer** memakai `pink-400` dengan teks `#111`. Jangan memakai teks putih di atas `pink-400`.
- **Teks atau link beraksen** pada latar putih memakai `pink-600`, bukan `pink-500` atau `pink-400`.
- **Hijau** hanya untuk makna positif atau lingkungan; jangan dipakai sebagai warna aksi umum.
- **Teks hijau** memakai `green-700` atau `green-800`. `green-500` hanya untuk fill, ikon, border, dan dekorasi.
- **Jangan menyandarkan makna pada warna saja**: badge status selalu disertai teks (Bisa, Menunggu, Habis).
- **Satu elemen pink dominan per layar** agar fokus tidak terpecah.
- Gradasi dipakai hemat: hero, header chatbot, avatar, progress, dan logo.

### 21.4 4. Kontras dan aksesibilitas

Target: teks normal minimal **4,5:1**, teks besar (18px tebal atau 24px) dan komponen UI minimal **3:1**.

| Kombinasi | Rasio (perkiraan) | Status |
|---|---|---|
| `#111` di atas `#FF7D99` | sekitar 7,8:1 | Lolos |
| Putih di atas `#FF7D99` | sekitar 2,4:1 | **Gagal**, jangan dipakai |
| `#E85F7E` di atas putih | sekitar 3,3:1 | **Gagal untuk teks kecil** (hanya fill dan teks besar) |
| `#C93E5F` di atas putih | sekitar 4,85:1 | Lolos |
| `#3A6F43` di atas putih | sekitar 5,9:1 | Lolos |
| `#65A26F` di atas putih | sekitar 3,0:1 | Hanya komponen UI dan fill, bukan teks kecil |

Catatan perbaikan dari mockup saat ini: `.eyebrow`, link, dan harga poin memakai `#E85F7E` (sekitar 3,3:1) pada teks 12–15px. Ganti ke `pink-600`. Semua rasio di atas adalah perkiraan hitung manual dan wajib diverifikasi ulang dengan alat kontras sebelum rilis.

### 21.5 5. Tipografi

#### 21.5.1 5.1 Keluarga font

| Peran | Font | Bobot | Fallback |
|---|---|---|---|
| UI dan konten | **Plus Jakarta Sans** | 400, 500, 600, 700, 800 | `system-ui, -apple-system, sans-serif` |
| Aksen emosional | **Lora** | 400, 600, 700, italic 400 dan 600 | `Georgia, serif` |

Sumber: Google Fonts, dengan `display=swap` dan `preconnect` ke `fonts.googleapis.com` dan `fonts.gstatic.com`.

#### 21.5.2 5.2 Aturan penggunaan

- **Plus Jakarta Sans** dipakai di hampir semua elemen: navigasi, tombol, form, tabel, kartu, judul.
- **Lora** dipakai **hanya** untuk (1) kata kunci italic pada judul hero, berwarna `pink-600`, dan (2) huruf "BB" pada logo. Jangan dipakai untuk badan teks, tombol, atau tabel.
- Maksimal satu frasa Lora per judul.

#### 21.5.3 5.3 Skala tipografi

| Elemen | Ukuran | Bobot | Catatan |
|---|---|---|---|
| Body | 15px | 400 | line-height 1,6 |
| H1 hero | `clamp(2rem, 4.4vw, 3.1rem)` | 800 | letter-spacing -0,03em; line-height 1,08 |
| H2 section | `clamp(1.5rem, 2.8vw, 2rem)` | 800 | letter-spacing -0,02em |
| Judul form | 1,6rem | 800 | |
| Angka statistik | 1,4–1,7rem | 800 | letter-spacing -0,02em |
| H3 kartu | 17px | 700 | |
| Teks kartu | 14px | 400 | warna `ink-muted` |
| Tombol, nav, chip | 13–14px | 600–700 | |
| Eyebrow | 12px | 700 | huruf kapital; letter-spacing 0,12em; warna `pink-600` |
| Header tabel | 12px | 700 | huruf kapital; letter-spacing 0,05em |
| Caption dan label kecil | 11–12px | 500–700 | tidak untuk informasi penting |

Pola: judul besar dan angka memakai bobot 800 dengan letter-spacing negatif agar rapat; label kecil huruf kapital diberi letter-spacing positif agar tetap terbaca.

#### 21.5.4 5.4 Aturan tipografi lainnya

- Lebar baris paragraf maksimal sekitar 52–56 karakter pada teks panjang.
- Teks fluid memakai `clamp()` untuk judul agar mulus di semua layar.
- Ukuran teks minimum untuk isi: 14px; 11px hanya untuk label pendukung.
- Hormati pengaturan ukuran teks pengguna (gunakan rem untuk judul).

### 21.6 6. Implementasi: design tokens

```css
:root{
  /* PINK */
  --pink-50:#FFF7F8; --pink-100:#FFE3E9; --pink-200:#FFC9D5; --pink-300:#FFA2B6;
  --pink-400:#FF7D99; --pink-500:#E85F7E; --pink-600:#C93E5F; --pink-700:#A32D4A; --pink-900:#5A1428;
  /* GREEN */
  --green-50:#EEF6EF; --green-100:#D7EAD9; --green-300:#9CC9A3;
  --green-500:#65A26F; --green-700:#3A6F43; --green-800:#2B5A33; --green-900:#1B3A21;
  /* NETRAL */
  --paper:#FFFFFF; --line:#F0DDE2; --ink:#241A1D; --ink-muted:#7A6A6E; --on-brand:#111;
  /* SEMANTIK */
  --success:#2B5A33; --success-bg:#D7EAD9;
  --warning:#C93E5F; --warning-bg:#FFE9EE;
  --danger:#B3263F;  --danger-bg:#FFE0E4;
  --info:#2F6F8F;    --info-bg:#DDEFF7;
  /* GRADASI */
  --grad-logo:radial-gradient(circle,#FF7D99 30%,#FFE3E9 100%);
  --grad-brand:linear-gradient(145deg,#FF7D99,#FFA2B6 45%,#FFE3E9);
  --grad-eco:linear-gradient(135deg,#65A26F,#3A6F43);
  /* FONT */
  --font:"Plus Jakarta Sans",system-ui,-apple-system,sans-serif;
  --serif:"Lora",Georgia,serif;
}
```

Token mode gelap didefinisikan ulang di bawah `@media (prefers-color-scheme: dark)` dan `:root[data-theme="dark"]`, mengikuti tabel 2.7.

### 21.7 7. Kriteria penerimaan

1. Semua warna di antarmuka berasal dari token; tidak ada hex lepas di komponen.
2. Teks normal memenuhi kontras 4,5:1 di mode terang dan gelap (diverifikasi dengan alat kontras).
3. Tidak ada teks putih di atas `pink-400`.
4. Teks atau link beraksen memakai `pink-600` atau lebih gelap pada latar terang.
5. Plus Jakarta Sans dan Lora dimuat hanya pada bobot yang dipakai (termasuk Lora 700 bila logo masih memakainya) dan fallback bekerja saat font gagal dimuat.
6. Lora hanya muncul pada kata aksen hero dan logo.
7. Status badge selalu menyertakan teks, tidak hanya warna.
8. Mode gelap mengikuti pengaturan sistem dan dapat dioverride manual.
9. Logo tampil identik di terang dan gelap (idealnya teks "BB" diubah menjadi path SVG).
