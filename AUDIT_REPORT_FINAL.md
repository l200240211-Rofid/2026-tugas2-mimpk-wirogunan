# Audit akhir MIM PK Wirogunan

Produksi dilaporkan aktif untuk Tugas 2 TIF1336 pada AWS EC2 di Asia Pacific (Jakarta), `ap-southeast-3`. Izin publikasi data dan beberapa verifikasi operasional masih **Pending**. Bagian riwayat di bawah mencatat kondisi saat audit 28 Desember 2026.

## Hasil deployment dan tindak lanjut yang tercatat

| Pemeriksaan | Hasil dan dasar pencatatan |
| --- | --- |
| Infrastruktur produksi | AWS EC2 `t3.small` dengan Ubuntu 24.04 LTS. Satu project Docker Compose menjalankan Nginx, frontend React, Django REST Framework melalui Gunicorn, dan PostgreSQL 17. Backend dan PostgreSQL dilaporkan `healthy`, serta frontend berjalan. Gunicorn dan PostgreSQL memakai jaringan internal Compose. [Overlay produksi](compose.production.yaml) |
| Domain dan HTTPS | Domain produksi menggunakan HTTPS dengan Nginx dan sertifikat Let's Encrypt untuk domain utama menurut laporan deployment. Website dan CMS diperiksa manual oleh pengguna. [Website produksi](https://mimpk-wirogunan.xyz/) |
| API, CMS, dan Swagger | Login CMS tersedia di [`/masuk`](https://mimpk-wirogunan.xyz/masuk). Pengguna melaporkan enam endpoint publik merespons HTTP `200` dan [healthcheck](https://mimpk-wirogunan.xyz/api/health/) menghasilkan `{"status":"ok"}`. Status URL `/api/` secara individual belum dikonfirmasi. Pada 29 Desember 2026, pengguna memverifikasi respons HTTP `200` untuk Swagger produksi melalui `Invoke-WebRequest`. [Swagger UI](https://mimpk-wirogunan.xyz/api/docs/) |
| Penyimpanan media | Unggahan aktif disimpan pada volume Docker persisten dan dibaca Nginx dari `/srv/media`. S3 privat hanya digunakan untuk transfer paket deployment. |
| Tes dan migrasi | **46/46 tes otomatis lulus** dengan PostgreSQL di AWS staging dalam **81,497 detik**. **24/24 migrasi** aplikasi `website` (`0001`–`0024`) berhasil di staging dan produksi berdasarkan laporan pengguna. [Hasil pengujian](README.md#hasil-pengujian) |
| Kompatibilitas rollback | Migrasi `0024` menetapkan default SQL berupa array JSON kosong (`[]`) pada empat kolom `gambar_disembunyikan`. Empat operasi insert dan healthcheck dengan image lama berhasil di staging. Image backend dan frontend versi sebelumnya dilaporkan tersedia. |
| Docker lokal | Pengguna melaporkan build dan startup berhasil, PostgreSQL serta backend `healthy`, dan data bertahan setelah restart. Pengujian Docker lokal terisolasi pada 29 Desember 2026 mencatat **46/46 tes otomatis lulus** dalam **27,043 detik**, **24/24 migrasi** aplikasi `website` (`0001`–`0024`) berhasil, backend dan PostgreSQL `healthy`, serta frontend berjalan. [Frontend pengujian lokal](http://localhost:3001/) |
| Backup dan restore | Backup PostgreSQL produksi (72 KB), media (18 MB), dan source sebelum pembaruan (55 KB) dilaporkan tersedia dan seluruh checksum terverifikasi. Restore database dan media pada staging terpisah berhasil. Full restore dari paket backup produksi masih **Pending**. [Catatan backup](README.md#backup-dan-restore) |
| Audit dependensi | Audit manual pengguna mencatat 0 temuan dari `npm audit` dan `npm audit --omit=dev`. `uv audit` mencatat satu temuan pada Pillow 13.0.0. [Advisory Pillow](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) |
| Secret historis | File contoh di working tree sudah dibersihkan. Pada pemeriksaan persiapan publikasi, kunci yang dibaca Django lokal dan kunci hasil resolusi Compose berbeda dari nilai historis. Nilai historis masih tercatat dalam riwayat Git. Verifikasi rotasi di semua lingkungan yang pernah memakainya masih **Pending**. |

## Verifikasi yang masih pending

| Temuan | Status |
| --- | --- |
| Rotasi secret historis | Konfirmasi rotasi pada semua instalasi yang pernah memakai nilai terekspos, termasuk proses Docker aktif bila terdampak. Penggunaan kunci produksi yang independen belum diverifikasi dalam audit ini. |
| SMTP | Konfigurasi telah diperiksa saat audit awal. Pengiriman email aktual melalui relay dan penerimaan pesan uji belum terverifikasi. |
| TLS dan HSTS | Perpanjangan otomatis sertifikat Let's Encrypt dan HTTPS untuk `www` belum terverifikasi. Status dua peringatan HSTS historis (`security.W005` dan `security.W021`) belum diperiksa ulang. Verifikasi header, redirect dan batas trafik dari luar proxy juga masih terbuka. |
| Pillow | Versi perbaikan stabil belum tersedia saat audit dilakukan. Pembaruan lockfile dan pemeriksaan ulang belum terverifikasi. |
| Izin publikasi dan sumber data | Bukti izin tertulis pengurus untuk domain, nama, logo, foto dan data nonpublik, termasuk foto siswa yang dapat dikenali, belum terdokumentasi. Konfirmasi sumber primer, tanggal pengambilan dan kredit aset dirinci di README. [Izin pengurus](README.md#izin-pengurus-madrasah) · [Sumber data](README.md#sumber-data) |
| Data aktif dan media | Pemeriksaan record, akun, kebijakan foto, dan mount media yang dirinci dalam audit awal belum tercatat selesai seluruhnya. |
| Full restore dari backup produksi | Pemulihan penuh dari paket backup produksi ke lingkungan terpisah belum diuji. Konfirmasi enkripsi penyimpanan backup juga masih **Pending**. |
| Clone bersih untuk demonstrasi | Pengujian dari clone bersih masih **Pending**. |
| Video dan PPT | Tautan video demonstrasi dan slide presentasi masih **Pending**. |

## Kontribusi tim kelas C

| Mahasiswa | Kontribusi | Riwayat Git lokal |
| --- | --- | --- |
| Hillary Aryodhito Juan M.Y (L200240215, kelas C) | Frontend React/Vite, halaman publik, komponen dan aset, routing, klien API, serta antarmuka CMS untuk staf. | [PR #1](https://github.com/l200240211-Rofid/2026-tugas2-mimpk-wirogunan/pull/1), **7 commit**, merge `f8028ce`. |
| Rofid Hidayatullah (L200240211, kelas C) | Backend DRF, model, migrasi, seed, REST API, API dan izin CMS, tes otomatis, infrastruktur Docker Compose dan Nginx, deployment EC2, serta ops untuk audit, sinkronisasi, backup, dan pemulihan. | [PR #2](https://github.com/l200240211-Rofid/2026-tugas2-mimpk-wirogunan/pull/2), **8 commit**, merge `7177983`. |

Untuk CMS, Hillary menangani interaksi staf di browser dan integrasi klien API. Rofid menangani endpoint, izin, dan penyimpanan di server. Jumlah commit masing-masing PR dihitung di luar commit merge.

## Riwayat audit 28 Desember 2026

Saat audit ulang, publikasi ditahan sampai temuan kritis dan verifikasi lingkungan aktif selesai. Audit saat itu dilakukan tanpa deployment, commit, push, perubahan riwayat Git atau PostgreSQL aktif, dan tanpa penghapusan SQLite, akun, media atau volume.

### Lulus saat audit

| Bagian | Hasil perbaikan dan pengujian |
| --- | --- |
| Environment lokal | `compose.yaml` tetap memakai port loopback 3000 untuk Nginx dan 8000 untuk Django. Proxy mempertahankan port pada header Host agar URL media lokal tetap benar. Compose lokal lolos validasi konfigurasi. Akses runtime lokal belum terverifikasi. |
| Environment produksi | Overlay `compose.production.yaml` memilih mode production, meniadakan port publik Gunicorn dan PostgreSQL, dan hanya memublikasikan port 80 serta 443 Nginx. Konfigurasi Django memaksa `DEBUG=False`, menolak wildcard origin produksi, memakai allowlist domain, mengaktifkan redirect HTTPS, cookie aman dan HSTS, serta mendukung SMTP STARTTLS atau TLS implisit. Contoh environment berisi isian kosong untuk secret dan keduanya lolos pemeriksaan. |
| Perilaku proxy yang disimulasikan | Nginx produksi dikonfigurasi untuk mengakhiri TLS langsung dan mengganti header forwarded. Django TestClient memverifikasi skema HTTP menghasilkan redirect, skema HTTPS menghasilkan HSTS tanpa redirect ulang, host tak dikenal ditolak, dan CORS produksi same-origin. SMTP diperiksa sebagai konfigurasi, tanpa kredensial uji ataupun pengiriman nyata. Uji ini tidak menjalankan Nginx dan TLS aktual. |
| Seed berita | Tiga berita disalin dari isi SQLite asli dengan slug yang sama. Sampul PPDB memakai `berita-ppdb.png`, ASAS memakai `berita-asas.png`, dan Milad memakai `berita-milad.png`. Hash sampul sumber dan aset build cocok. Seed hanya menambah slug yang belum ada. CMS dan Django Admin menjaga slug berita seed pada pengeditan. Startup mengisi berita hanya saat membuat profil awal. Seed historis tidak dipanggil saat startup dan ditolak di mode production. |
| Basis data baru | Simulasi migrasi dan inisialisasi SQLite terisolasi menghasilkan 22 pengurus, 3 berita, 7 prestasi, 7 agenda, 6 fasilitas aktif dari 8 record, dan 3 entri galeri. Dua fasilitas lama tetap tercatat sebagai arsip nonaktif. Menjalankan inisialisasi atau seed berita berulang tidak menambah duplikasi dan mempertahankan suntingan CMS yang diuji. |
| Lockfile Python | Gunicorn diperbarui ke 27.0.1. URL distribusi, SHA-256, ukuran, waktu unggah, dan dependensi dasar dicocokkan dengan metadata resmi PyPI. `uv lock --check --offline --no-cache` lulus. Paket baru belum dijalankan di container. |
| Pembatasan akses | Tes backend memastikan login dan kontak menghasilkan 429 setelah kuota pengujian. Overlay produksi menambah pembatasan Nginx per IP untuk POST login CMS, login Django Admin, dan formulir kontak, dengan zona yang dibagi antar-worker Nginx. Uji integrasi batas trafik dari luar proxy masih tertunda. |
| Backend | `manage.py check` lulus, `makemigrations --check --dry-run` tidak menemukan perubahan skema, dan 40 tes backend lulus pada database sementara, termasuk seed, sampul, hak akses, logout, status pesan, dan batas trafik. |
| Frontend dan API | Lint dan build lulus. Audit API mencakup 64 rute kanonis pada basis data terisolasi. Regresi Chromium mencakup 61 rute publik dan admin pada 360, 390, 768, 1024, 1440, dan 1920 piksel menggunakan respons API dari basis data uji. Navigasi, placeholder 3:4, flip card, filter, serta status loading, kosong, gagal, dan coba lagi lulus pada skenario tersebut. Tidak ditemukan overflow halaman atau gambar lokal rusak. Desain tidak diubah. |
| Dokumentasi | README utama dan frontend diperbarui. Panduan backend memuat variabel environment, domain dan HTTPS, SMTP, pembuatan backup, restore ke volume staging terpisah, dan rollback. Belum ada URL deployment publik. |

### Perlu perbaikan saat audit

- **SMTP, HSTS, dan TLS operasional.** `check --deploy` profil produksi berstatus 0 tanpa error. Dua peringatan yang masih terbuka ialah `security.W005` dan `security.W021`, karena HSTS dibatasi pada domain situs dan belum memakai preload. Evaluasi seluruh subdomain sebelum memperluas kebijakan. Jalankan pemeriksaan Nginx, sertifikat, redirect, dan kirim email uji melalui relay yang benar di staging. [Checklist deployment Django](https://docs.djangoproject.com/en/6.1/howto/deployment/checklist/)
- **Pillow dan audit rantai dependensi.** Pillow dipertahankan di 13.0.0. Advisory CVE-2026-137940 mengenai `ImageMath`. Jalur itu tidak ditemukan dalam kode proyek dan advisory belum mencantumkan rilis stabil yang diperbaiki pada saat pemeriksaan. Tunggu rilis stabil, lalu perbarui lockfile dan jalankan pemeriksaan ulang. `uv audit` gagal menjangkau OSV dan `npm audit` gagal menjangkau registry. Build/install image Linux serta pemindaian dependensi transitif masih tertunda. [Metadata Gunicorn](https://pypi.org/pypi/gunicorn/27.0.1/json) · [Advisory Pillow](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) · [Jadwal rilis Pillow](https://github.com/python-pillow/Pillow/issues/10276)
- **Jejak lama pada sumber SQLite yang dipertahankan.** Masih ada Heru Nugroho, tiga agenda arsip lama, enam prestasi arsip lama, teks misi lama, foto profil gedung lama, dan rujukan Al-Kautsar pada enam fasilitas. Statistik sumber tetap 2015, 294, 23, dan 2. Backup dan audit SQLite dilakukan secara baca saja. Temuan sumber tidak menunjukkan kondisi PostgreSQL aktif. Jangan menyalin record atau kolom tersebut secara massal. Hasil rinci disimpan sebagai `audit-local.json` di direktori backup privat yang diabaikan Git. Lihat [prosedur audit dan backup](ops/sinkronisasi-mimpk.md#audit-dan-backup).

### Kritis atau belum terverifikasi saat audit

1. **Temuan pada saat audit awal.** Kunci historis pada `backend/.env.example` di commit `4f3fe7b9ff` sama dengan kunci yang masih dipakai `backend/.env`. Kunci efektif Compose yang berasal dari `.env` akar berbeda. Semua file contoh di working tree sudah tanpa nilai literal. Nilai lama masih ada dalam riwayat dan index Git, yang tidak diubah. Rotasi kunci `backend/.env` serta setiap lingkungan lain yang pernah memakai nilai historis tersebut. Jangan mempertahankan kunci terekspos sebagai fallback. Gunakan kunci baru yang independen untuk produksi. Tidak ada nilai kunci yang ditampilkan dalam audit. [Panduan SECRET_KEY Django](https://docs.djangoproject.com/en/6.1/ref/settings/#secret-key)
2. **Docker, PostgreSQL, dan media aktif tidak dapat diperiksa.** Kedua endpoint Docker Desktop menolak akses, dan koneksi ke `127.0.0.1:3000` gagal. Backup SQLite dan media sumber selesai, tetapi backup PostgreSQL maupun volume Docker belum bisa dibuat. Tidak ada akses tulis ke target. Dari terminal yang memiliki akses Docker, jalankan `python ops/audit_mimpk.py --docker` untuk memeriksa record aktual, akun `<USERNAME_ADMIN_OPERASIONAL>`, 22 pengurus, kepala madrasah M. Ibnu Haris, 3 berita, 7 prestasi, 7 agenda, 6 fasilitas aktif, statistik, kebijakan foto, dan mount media. Validasi ulang API serta persistensi setelah restart terkontrol. Gunakan backup PostgreSQL dan media yang sudah diverifikasi sebelum mempertimbangkan perubahan data.

Pada verifikasi persiapan publikasi, kunci yang dibaca oleh pengaturan Django lokal dan kunci dari hasil resolusi konfigurasi Compose sudah berbeda dari kunci historis. Kunci historis masih ada di riwayat dan indeks Git. Status proses Docker aktif dan instalasi lain belum diverifikasi.

**Artefak lokal pengujian** tersimpan di `<DIREKTORI_ARTEFAK_UJI_PRIVAT>`. Nama berkasnya `backend-report.json`, `browser-report.json`, dan `browser-interactions.json`.
