<p align="center">
  <img src="frontend/public/logo%20hijau.png" alt="Logo MIM PK Wirogunan" width="100">
</p>

# MIM PK Wirogunan

**Islami, Cerdas, dan Mandiri**

Website madrasah dan dashboard pengurus untuk Tugas 2 TIF1336 Pemrograman Web Berbasis Framework.

**Deployment produksi dilaporkan aktif** di AWS EC2 Jakarta. [Website HTTPS](https://mimpk-wirogunan.xyz/) · [Login CMS](https://mimpk-wirogunan.xyz/masuk) · [Swagger UI](https://mimpk-wirogunan.xyz/api/docs/)

![Django REST Framework](https://img.shields.io/badge/Django%20REST-Framework-092E20)
![React dan Vite](https://img.shields.io/badge/React%20%2B%20Vite-Frontend-646CFF)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1)
![Docker Compose](https://img.shields.io/badge/Docker-Compose-2496ED)

[Repositori proyek](https://github.com/l200240211-Rofid/2026-tugas2-mimpk-wirogunan) · [Ketentuan resmi Tugas 2](https://github.com/tif1336/2026-tugas2-membangun-website-prm-aum-dengan-drf#tugas-2--website-prmaum-dengan-django-rest-framework-dan-nextjsvite)

## Tim pengembang

| Nama                       | NIM        | Kelas |
| -------------------------- | ---------- | :---: |
| Rofid Hidayatullah         | L200240211 |   C   |
| Hillary Aryodhito Juan M.Y | L200240215 |   C   |

Program Studi Informatika, Universitas Muhammadiyah Surakarta.

## Deskripsi dan tujuan

**MI Muhammadiyah Program Khusus Wirogunan** adalah Amal Usaha Muhammadiyah di bidang pendidikan. Madrasah berada di Kranggan Kulon, Wirogunan, Kartasura, Sukoharjo, dengan **PRM Wirogunan** sebagai organisasi induk yang dicatat dalam konfigurasi profil awal.

Aplikasi menyediakan informasi madrasah bagi masyarakat dan memungkinkan pengurus memperbarui konten tanpa mengubah kode. React menangani tampilan dan navigasi, sedangkan Django REST Framework menyediakan API untuk membaca data publik, mengirim pesan kontak, serta mengelola konten sesuai izin staf.

## Fitur

| Bagian                                  | Fitur yang tersedia                                                                                                                                                                                                                                                                   |
| --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Beranda `/`                             | Hero slider, statistik madrasah, program unggulan, fasilitas terpilih, berita terbaru, dan agenda.                                                                                                                                                                                    |
| Profil `/profil`                        | Profil, sejarah, visi dan misi, sambutan, bagan organisasi, serta direktori guru dan karyawan.                                                                                                                                                                                        |
| Program `/layanan` dan `/layanan/:slug` | Daftar dan detail program madrasah.                                                                                                                                                                                                                                                   |
| Berita `/berita` dan `/berita/:slug`    | Pencarian, pagination, detail artikel, dan berita terkait.                                                                                                                                                                                                                            |
| Agenda, prestasi, dan fasilitas         | `/agenda` untuk kegiatan, `/prestasi` untuk capaian madrasah, dan `/fasilitas` untuk katalog dengan filter kategori, flip card, dan galeri.                                                                                                                                           |
| Kontak `/kontak`                        | Informasi kontak, peta, formulir pesan dengan validasi, serta informasi dan brosur SPMB.                                                                                                                                                                                              |
| Dashboard `/kelola`                     | Ringkasan, draf dan publikasi berita dengan sampul, daftar pesan dan indikator belum dibaca, serta modul konten sesuai izin staf.                                                                                                                                                     |
| Slider Beranda                          | Kelola slide, gambar, judul, subjudul, urutan, dan status aktif. Slide tanpa gambar tidak tampil di beranda.                                                                                                                                                                          |
| Profil dan sambutan                     | Menu Sambutan serta Visi dan Misi tersedia terpisah dari editor profil. Nama, gelar, jabatan, dan foto Kepala Madrasah diambil dari data personel aktif, sedangkan teks disimpan di Profil dan disunting melalui menu Sambutan.                                                       |
| Gambar dan Galeri Madrasah              | Pratinjau sebelum simpan, unggah, ganti, atau kosongkan gambar melalui CMS, termasuk gambar fasilitas, sampul berita, poster prestasi, dan brosur. Foto galeri dapat ditambah, diurutkan, dan disunting. Gambar bawaan yang sengaja dihapus tidak muncul kembali pada halaman publik. |
| Kontak dan SPMB                         | Kelola alamat, kontak, jam layanan, peta, media sosial, informasi pendaftaran, dan brosur depan serta belakang. Tautan WhatsApp memakai format `wa.me`. Nomor atau brosur yang belum tersedia ditandai pada halaman kontak.                                                           |
| Pengaturan dan Django Admin             | CMS juga mengelola struktur, personel, program, fasilitas, prestasi, agenda, dan tautan. Pengelolaan akun staf, grup, dan izin tersedia bagi superuser. Django Admin tersedia untuk administrasi teknis melalui `/admin/`.                                                            |

## Technology stack

| Lapisan                | Teknologi                                                                                                                                                                                 |
| ---------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Frontend               | React 19, Vite 8, React Router, Axios, Lucide, dan CSS. Build Docker menggunakan Node.js 24 dan `package-lock.json`.                                                                      |
| Backend                | Python 3.13, Django 6.1, Django REST Framework, django-cors-headers, drf-spectacular, Pillow, dan uv dengan `uv.lock`.                                                                    |
| Basis data             | SQLite untuk pengembangan tanpa Docker. PostgreSQL 17 untuk Compose lokal dan produksi.                                                                                                   |
| Penyajian aplikasi     | Gunicorn sebagai server WSGI dan Nginx sebagai reverse proxy serta penyaji frontend, aset statis, dan media.                                                                              |
| Penyimpanan media      | Penyimpanan file Django pada volume Docker persisten. Nginx membaca unggahan dari `/srv/media`.                                                                                           |
| Infrastruktur produksi | AWS EC2 `t3.small`, Ubuntu 24.04 LTS, AWS Region Asia Pacific (Jakarta) `ap-southeast-3`, dan Docker Compose. Amazon S3 dipakai sebagai perantara privat untuk transfer paket deployment. |

## Arsitektur

Diagram berikut menunjukkan konfigurasi Compose lokal yang tersedia di workspace.

```mermaid
flowchart LR
    Browser["Browser pengguna dan pengurus"]
    subgraph Local["Docker Compose lokal · mimpk-wirogunan"]
        Nginx["Nginx · localhost:3000"]
        FE["React + Vite · situs dan CMS"]
        API["Gunicorn · Django REST Framework"]
        DB[("PostgreSQL 17 · volume database")]
        Media[("Volume media · /srv/media")]
        Static[("Volume static · aset Django Admin")]
    end

    Browser --> Nginx
    Nginx -->|Halaman dan aset frontend| FE
    FE -->|Browser meminta /api melalui Nginx| Nginx
    Nginx -->|/api dan /admin| API
    API -->|ORM Django| DB
    API -->|Unggahan| Media
    API -->|collectstatic| Static
    Nginx -->|Membaca /media| Media
    Nginx -->|Membaca /static| Static
```

### Arsitektur produksi AWS

Frontend, backend, dan PostgreSQL berjalan melalui Docker Compose pada satu instance EC2. Nginx mengakhiri TLS dan melayani frontend serta API dari origin yang sama. Gunicorn dan PostgreSQL hanya diakses melalui jaringan internal Compose.

```mermaid
flowchart LR
    Browser["Browser pengguna dan pengurus"]
    Operator["Operator rilis"]
    S3["Amazon S3 privat · transfer paket"]
    subgraph EC2["AWS EC2 t3.small · ap-southeast-3 · Ubuntu 24.04 LTS"]
        Paket["Paket deployment pada host"]
        subgraph Compose["Docker Compose produksi"]
            Nginx["Nginx · frontend React · HTTPS"]
            API["Gunicorn · Django REST Framework"]
            DB[("PostgreSQL 17 · volume database")]
            Media[("Volume media persisten · /srv/media")]
        end
    end

    Browser -->|HTTPS · mimpk-wirogunan.xyz| Nginx
    Nginx -->|/api dan /admin| API
    API -->|ORM Django| DB
    API -->|Unggahan| Media
    Nginx -->|Membaca /media| Media
    Operator -->|Unggah paket privat| S3
    S3 -. Unduh paket deployment .-> Paket
```

Media aktif menggunakan volume Docker persisten yang dibaca Nginx melalui `/srv/media`. Amazon S3 hanya digunakan untuk transfer paket deployment melalui bucket privat.

## Preview website

**Pending.** Belum ada screenshot asli situs atau dashboard yang dapat dirujuk dari repositori. Logo dan foto konten yang tersedia di `frontend/public/` merupakan aset situs.

## Struktur direktori

```text
.
├── backend/
│   ├── config/                      # Pengaturan Django, URL, dan healthcheck
│   ├── website/                     # Model, API, izin, migrasi, seed, dan tes
│   ├── manage.py
│   ├── pyproject.toml
│   └── uv.lock
├── frontend/
│   ├── public/                      # Logo dan aset publik
│   ├── src/                         # Halaman, komponen, CMS, dan klien API
│   ├── nginx.conf
│   └── package-lock.json
├── ops/                             # Audit, sinkronisasi, backup, dan pemulihan
├── compose.yaml                     # Stack lokal
├── compose.production.yaml          # Overlay konfigurasi produksi
├── AUDIT_REPORT_FINAL.md
└── README.md
```

## Instalasi lokal dan Docker Compose

Clone repositori proyek, lalu masuk ke direktori kerja.

```powershell
git clone https://github.com/l200240211-Rofid/2026-tugas2-mimpk-wirogunan.git
cd 2026-tugas2-mimpk-wirogunan
```

### Tanpa Docker

Siapkan Python 3.13, uv, dan Node.js 24. Dari `backend/`, buat `.env` berdasarkan `backend/.env.example` jika belum ada. Isi `SECRET_KEY` acak. Jika `DATABASE_URL` kosong, Django memakai SQLite lokal. Gunakan database pengembangan terpisah bila SQLite lama berisi data yang perlu dipertahankan.

```powershell
uv sync --locked
uv run --locked python manage.py migrate
uv run --locked python manage.py inisialisasi_cms
uv run --locked python manage.py runserver
```

Pada terminal terpisah, dari `frontend/`, buat `.env` berdasarkan `frontend/.env.example` jika belum ada. Pastikan origin Vite diizinkan oleh CORS Django, lalu jalankan perintah berikut.

```powershell
npm ci
npm run dev
```

Vite menggunakan `http://localhost:5173` dan Django menggunakan `http://127.0.0.1:8000` secara default. `inisialisasi_cms` menyiapkan profil, grup pengurus, dan tiga berita awal saat profil baru dibuat. Seed historis `seed_data` memuat data SDIT Al-Kautsar dan berada di luar alur inisialisasi Wirogunan.

### Docker Compose

Gunakan Docker Desktop, Compose 2.24.4 atau lebih baru, dan BuildKit. Untuk instalasi baru, buat `.env` di akar proyek dari [.env.example](.env.example). Isi `DJANGO_SECRET_KEY` acak dan `POSTGRES_PASSWORD`. Untuk volume PostgreSQL yang sudah terinisialisasi, pertahankan password yang dipakai volume tersebut.

```powershell
docker compose -p mimpk-wirogunan config --quiet
docker compose -p mimpk-wirogunan up -d --build
docker compose -p mimpk-wirogunan ps
```

| Akses lokal     | Alamat                                                          |
| --------------- | --------------------------------------------------------------- |
| Website         | [localhost:3000](http://localhost:3000/)                        |
| Login CMS       | [localhost:3000/masuk](http://localhost:3000/masuk)             |
| Django Admin    | [localhost:3000/admin/](http://localhost:3000/admin/)           |
| Swagger UI      | [localhost:3000/api/docs/](http://localhost:3000/api/docs/)     |
| Healthcheck API | [localhost:8000/api/health/](http://localhost:8000/api/health/) |

Untuk instalasi baru yang belum memiliki administrator, jalankan `docker compose -p mimpk-wirogunan exec backend python manage.py createsuperuser`. PostgreSQL, media, dan aset statis Django menggunakan volume persisten.

## Konfigurasi environment

| Lingkungan       | Contoh berkas                                      | Variabel utama                                                                                                                                      |
| ---------------- | -------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| Django lokal     | [backend/.env.example](backend/.env.example)       | `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `CORS_ALLOWED_ORIGINS`, dan `DATABASE_URL`.                                         |
| Vite lokal       | [frontend/.env.example](frontend/.env.example)     | `VITE_API_URL`, `VITE_DJANGO_ADMIN_URL`, serta `VITE_KONTAK_WA_MADRASAH` opsional sebagai nomor kontak publik.                                      |
| Compose lokal    | [.env.example](.env.example)                       | `DJANGO_SECRET_KEY`, `POSTGRES_PASSWORD`, `PORT_WEB`, `DJANGO_DEBUG`, serta allowlist dan origin dengan awalan `DJANGO_`.                           |
| Overlay produksi | [.env.production.example](.env.production.example) | `DJANGO_PUBLIC_HOST`, `DJANGO_TLS_DIR`, `DJANGO_HSTS_SECONDS`, `DJANGO_SMTP_HOST`, `DJANGO_FROM_EMAIL`, opsi SMTP, dan kunci database serta Django. |

Build Docker frontend memakai `/api` dan `/admin/` pada origin yang sama. Nilai `VITE_*` dapat dibaca browser. Simpan kredensial sebagai environment privat di backend dan gunakan `docker compose config --quiet` untuk memeriksa konfigurasi tanpa mencetak nilainya. Folder sertifikat produksi berisi `fullchain.pem` dan `privkey.pem` di luar Git.

## Dokumentasi REST API

Skema OpenAPI tersedia melalui `GET /api/schema/`, dokumentasi interaktif melalui `GET /api/docs/`, dan pemeriksaan layanan melalui `GET /api/health/`.

| Metode dan endpoint publik                                              | Keterangan                                                                                                                                                          |
| ----------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `GET /api/profil/`, `GET /api/kontak/`                                  | Profil tunggal serta kontak dan pengaturan SPMB.                                                                                                                    |
| `GET /api/pengurus/`, `GET /api/struktur/`, `GET /api/hero/`            | Pengurus aktif, struktur organisasi, dan hero slider. Gunakan `?direktori=1` untuk direktori personel.                                                              |
| `GET /api/layanan/`, `GET /api/layanan/{slug}/`                         | Daftar dan detail program.                                                                                                                                          |
| `GET /api/berita/`, `GET /api/berita/{slug}/`                           | Berita terbit. Daftar memakai enam item per halaman dengan `?page=` dan pencarian `?search=`. Detail draf atau berita yang belum waktunya terbit mengembalikan 404. |
| `GET /api/agenda/?waktu=akan-datang`, `GET /api/agenda/?waktu=selesai`  | Filter jadwal mendatang atau kegiatan yang sudah selesai.                                                                                                           |
| `GET /api/prestasi/`, `GET /api/prestasi/{id}/`                         | Daftar dan detail prestasi yang dipublikasikan.                                                                                                                     |
| `GET /api/fasilitas/`, `GET /api/galeri-fasilitas/`, `GET /api/tautan/` | Katalog fasilitas aktif, galeri, dan tautan terkait. Fasilitas mendukung `?beranda=1`.                                                                              |
| `GET /api/kontak/brosur/{sisi}/`                                        | Unduhan brosur `depan` atau `belakang` yang telah diunggah.                                                                                                         |
| `POST /api/pesan/`                                                      | Kirim pesan kontak. Isi minimal 20 karakter. Respons `201` menandakan berhasil, `400` menandakan validasi gagal, dan `429` menandakan batas pengiriman tercapai.    |

| Metode dan endpoint staf                                                    | Keterangan                                                                                                                    |
| --------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `POST /api/auth/token/`, `GET /api/auth/me/`, `POST /api/auth/logout/`      | Login token staf, informasi akun aktif, dan pencabutan token.                                                                 |
| `GET /api/kelola/ringkasan/`                                                | Statistik dashboard. Total pesan belum dibaca dihitung dari database dan terpisah dari pencarian maupun halaman daftar pesan. |
| `GET/POST /api/kelola/berita/`, `GET/PATCH/DELETE /api/kelola/berita/{id}/` | Kelola berita sesuai izin. Unggahan sampul menggunakan `multipart/form-data`.                                                 |
| `GET /api/kelola/pesan/`, `GET/PATCH /api/kelola/pesan/{id}/`               | Daftar, detail, dan perubahan status `sudah_dibaca`. Isi pesan bersifat baca saja.                                            |
| `/api/kelola/{modul}/`                                                      | Modul CMS lain mengikuti izin model, izin per bagian, atau akses superuser. Lihat Swagger untuk metode tiap modul.            |

## Autentikasi, penyimpanan token, dan logout

Login CMS melalui `/masuk` memakai **TokenAuthentication** bawaan DRF untuk staf aktif. Klien menyimpan token di memori dan `sessionStorage` agar sesi tab bertahan saat halaman dimuat ulang. Request CMS membawa header `Authorization: Token <token>`. Django memeriksa izin di API. Antarmuka juga mengarahkan pengunjung tanpa sesi ke `/masuk`.

Token server tidak memiliki masa berlaku otomatis berdasarkan waktu dan tidak memakai mekanisme refresh. Token tetap dapat digunakan selama belum dicabut dan akun masih memenuhi syarat akses. Berakhirnya sesi tab hanya menghapus salinan token di browser. [Dokumentasi TokenAuthentication DRF](https://www.django-rest-framework.org/api-guide/authentication/#tokenauthentication)

Jika request CMS dengan token yang sedang aktif mendapat **HTTP 401**, interceptor menghapus token dari memori dan `sessionStorage`, lalu dashboard mengarahkan pengguna ke `/masuk` untuk login ulang. Respons **HTTP 403** saat memeriksa `/auth/me/` juga membersihkan sesi. Respons 403 pada endpoint lain diperlakukan sebagai penolakan izin tanpa menghapus sesi.

JavaScript pada origin yang sama dapat membaca `sessionStorage`, sehingga XSS dapat mengekspos token. Tampilkan konten kiriman sebagai teks, hindari menjalankan HTML tak tepercaya, gunakan HTTPS, dan jangan menuliskan token ke log atau repositori. Django Admin memakai sesi dan perlindungan CSRF secara terpisah.

Saat keluar, server mencabut token melalui `POST /api/auth/logout/` dan frontend menghapus token lokal. Perubahan kata sandi melalui CMS juga mencabut token yang ada. Jika request logout gagal, token lokal tetap dihapus dan pencabutan di server belum terkonfirmasi.

## Hasil pengujian

**Riwayat audit 28 Desember 2026.** Pemeriksaan berikut memakai basis data terisolasi. [Riwayat dan tindak lanjut audit](AUDIT_REPORT_FINAL.md)

| Pemeriksaan     | Hasil yang tercatat                                                                                                              |
| --------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| Django          | `manage.py check` lulus, `makemigrations --check --dry-run` tidak mendeteksi perubahan skema, dan **40 tes backend** lulus.      |
| Django produksi | `manage.py check --deploy` selesai tanpa error dengan peringatan HSTS subdomain dan preload.                                     |
| Frontend        | `npm run lint` dan `npm run build` lulus.                                                                                        |
| API terisolasi  | Audit mencakup **64 rute kanonis**, termasuk izin akses, logout, pesan kontak, dan validasi unggahan.                            |
| Regresi browser | **61 rute publik dan admin** diperiksa di Chromium pada lebar 360, 390, 768, 1024, 1440, dan 1920 piksel dengan respons API uji. |
| Compose         | Validasi konfigurasi lokal dan overlay produksi lulus.                                                                           |

**Pengujian manual Docker oleh pengguna**

| Pemeriksaan                                            | Hasil                                      |
| ------------------------------------------------------ | ------------------------------------------ |
| Build image backend dan frontend                       | Berhasil.                                  |
| PostgreSQL dan backend                                 | Kedua layanan berstatus `healthy`.         |
| Frontend                                               | Berhasil berjalan.                         |
| Restart layanan                                        | Persistensi data setelah restart berhasil. |
| Menjalankan proyek dari clone bersih untuk demonstrasi | **Pending**.                               |

**Pengujian Docker lokal terisolasi pada 29 Desember 2026, berdasarkan hasil verifikasi pengguna**

| Pemeriksaan                | Hasil                                                 |
| -------------------------- | ----------------------------------------------------- |
| Tes otomatis               | **46/46 lulus** dalam **27,043 detik**.               |
| Migrasi aplikasi `website` | **24/24 berhasil** (`0001`–`0024`).                   |
| Backend dan PostgreSQL     | Kedua layanan berstatus `healthy`.                    |
| Frontend                   | Berjalan di [localhost:3001](http://localhost:3001/). |

**Pengujian AWS staging dan verifikasi produksi berdasarkan laporan pengguna**

| Lingkungan  | Pemeriksaan                         | Hasil                                                                                                                                                                                                               |
| ----------- | ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| AWS staging | Suite PostgreSQL                    | **46/46 tes otomatis lulus** dalam **81,497 detik**. Django system check tidak menemukan masalah.                                                                                                                   |
| AWS staging | Migrasi dan kompatibilitas rollback | **24/24 migrasi** aplikasi `website` (`0001`–`0024`) berhasil. Keempat kolom `gambar_disembunyikan` memiliki default SQL array JSON kosong (`[]`). Empat operasi insert dan healthcheck dengan image lama berhasil. |
| Produksi    | Migrasi                             | **24/24 migrasi** aplikasi `website` (`0001`–`0024`) berhasil diterapkan.                                                                                                                                           |
| Produksi    | Layanan                             | Backend dan PostgreSQL `healthy`. Frontend berjalan.                                                                                                                                                                |
| Produksi    | API publik                          | Enam endpoint publik menghasilkan HTTP `200`. Healthcheck menghasilkan `{"status":"ok"}`.                                                                                                                           |
| Produksi    | Tampilan                            | Website dan CMS diperiksa secara manual oleh pengguna.                                                                                                                                                              |

**Audit dependensi manual oleh pengguna**

| Perintah               | Hasil                                                                                                                                                                                                          |
| ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `npm audit`            | 0 kerentanan terdeteksi.                                                                                                                                                                                       |
| `npm audit --omit=dev` | 0 kerentanan terdeteksi.                                                                                                                                                                                       |
| `uv audit`             | 1 kerentanan pada Pillow 13.0.0. Versi perbaikan belum tersedia saat audit dilakukan. Status pembaruan dan audit ulang masih **Pending**. [CVE-2026-137940](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) |

Dari `backend/`, jalankan `uv run --locked python manage.py check`, `uv run --locked python manage.py makemigrations --check --dry-run`, dan `uv run --locked python manage.py test` dengan konfigurasi database pengembangan yang terpisah dari data aktif. Dari `frontend/`, jalankan `npm run lint` dan `npm run build`.

## Sumber data

Tanggal publikasi konten berbeda dari tanggal pengambilan data. Kolom tanggal menggunakan **Pending** bila tanggal pengambilan belum terdokumentasi.

| Data                                              | Sumber atau jejak di proyek                                                                                                                                                                              | Tanggal pengambilan |
| ------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------- |
| Identitas, profil, sejarah, visi, dan misi        | [Profil awal dan inisialisasi CMS](backend/website/management/commands/inisialisasi_cms.py), serta materi profil dari migrasi proyek. Konfirmasi sumber primer untuk narasi profil **Pending**.          | **Pending**         |
| Susunan pengurus dan struktur                     | [Migrasi personel](backend/website/migrations/0013_data_personel_wirogunan.py) dan [data awal CMS](backend/website/migrations/0020_data_awal_cms.py). Dokumen asal atau konfirmasi pengurus **Pending**. | **Pending**         |
| Berita PPDB, ASAS, dan Milad Muhammadiyah         | [Instagram MIM PK Wirogunan](https://www.instagram.com/mimpkwirogunan/) yang disebut dalam [seed berita](backend/website/management/commands/seed_berita.py). Tautan per unggahan **Pending**.           | **Pending**         |
| Prestasi                                          | [Instagram MIM PK Wirogunan](https://www.instagram.com/mimpkwirogunan/) sebagaimana dirujuk oleh migrasi prestasi Wirogunan. Tautan per unggahan **Pending**.                                            | **Pending**         |
| Program, agenda, fasilitas, galeri, dan statistik | Data proyek pada migrasi dan katalog Wirogunan. Rujukan primer, tanggal, dan kredit tiap foto **Pending**.                                                                                               | **Pending**         |
| Kontak, SPMB, dan media sosial                    | [Konfigurasi kontak frontend](frontend/src/contactDetails.js) dan pengaturan CMS lokal. Dokumen konfirmasi untuk rincian kontak dan brosur **Pending**.                                                  | **Pending**         |
| Tautan terkait                                    | [PDM Kabupaten Sukoharjo](https://pdmsukoharjo.or.id/), [Pimpinan Pusat Muhammadiyah](https://muhammadiyah.or.id/), dan [Kementerian Agama RI](https://kemenag.go.id/).                                  | **Pending**         |

Seed dan rujukan SDIT Al-Kautsar dicatat terpisah sebagai arsip proyek lama. Jejak data lama dan status verifikasinya tersedia pada [audit akhir](AUDIT_REPORT_FINAL.md).

## Izin pengurus madrasah

| Hal yang perlu dikonfirmasi                                                                  | Status      |
| -------------------------------------------------------------------------------------------- | ----------- |
| Nama dan jabatan pengurus yang memberi izin                                                  | **Pending** |
| Tanggal dan ruang lingkup izin penggunaan nama, logo, dokumentasi foto, serta data nonpublik | **Pending** |
| Bukti izin tertulis, termasuk untuk foto siswa yang dapat dikenali                           | **Pending** |

Verifikasi izin dan kredit aset sebelum publikasi. Jangan unggah lembar izin bertanda tangan, kontak pribadi, atau kredensial demo ke GitHub. Sesuai ketentuan dosen, lembar izin dan akun demo staf disampaikan melalui jalur pengumpulan yang ditentukan.

## Backup dan restore

Gunakan skrip berikut dari terminal yang memiliki akses Docker. Pilih direktori privat di luar Git.

```powershell
python ops/backup_mimpk_docker.py --backup-dir '<direktori-pribadi-di-luar-repo>'
```

Skrip menyiapkan dump PostgreSQL format custom, arsip volume media, dan laporan bertanggal berisi ukuran, SHA-256, serta hasil verifikasi `pg_restore --list` dan keterbacaan arsip. Simpan konfigurasi rahasia dan cadangan secara privat. Uji restore hanya pada proyek staging terpisah dengan database dan volume kosong. [Prosedur backup dan restore](ops/backup-mimpk.md)

**Backup 28 Desember 2026, berdasarkan pengujian manual pengguna**

| Pemeriksaan                          | Hasil               |
| ------------------------------------ | ------------------- |
| Backup PostgreSQL                    | Berhasil.           |
| Backup seluruh volume media          | Berhasil.           |
| Verifikasi dump melalui `pg_restore` | Berhasil.           |
| Keterbacaan arsip media              | Arsip dapat dibaca. |
| SHA-256                              | Checksum tercatat.  |

**Backup produksi, restore staging, dan rollback berdasarkan laporan pengguna**

| Pemeriksaan                       | Hasil                                                      |
| --------------------------------- | ---------------------------------------------------------- |
| Backup PostgreSQL produksi        | 72 KB.                                                     |
| Backup media produksi             | 18 MB.                                                     |
| Backup source sebelum pembaruan   | 55 KB.                                                     |
| Verifikasi checksum               | Seluruh checksum backup produksi berhasil diverifikasi.    |
| Image rollback                    | Image backend dan frontend versi sebelumnya tersedia.      |
| Restore staging                   | Restore database dan media pada staging terpisah berhasil. |
| Full restore dari backup produksi | **Pending**. Belum diuji secara terpisah.                  |
| Enkripsi penyimpanan backup       | **Pending** konfirmasi.                                    |

Saat rollback image, pertahankan migrasi `0023` dan `0024` agar default SQL tetap tersedia untuk image lama yang menyisipkan record tanpa kolom visibilitas. Uji pemulihan data pada volume staging terpisah sebelum pengalihan.

## Panduan deployment

Produksi dilaporkan berjalan pada AWS EC2 `t3.small` dengan Ubuntu 24.04 LTS di Asia Pacific (Jakarta), `ap-southeast-3`. Satu project Docker Compose menjalankan Nginx dengan frontend React, backend Django DRF melalui Gunicorn, dan PostgreSQL 17. Nginx mengakhiri TLS menggunakan sertifikat Let's Encrypt untuk domain utama serta menyajikan frontend dan API pada origin yang sama. Gunicorn dan PostgreSQL menggunakan jaringan internal Compose. Overlay produksi mengatur `DEBUG=False`, cookie aman, dan HSTS. [Overlay produksi](compose.production.yaml)

1. Siapkan paket rilis yang telah disanitasi dan transfer melalui bucket S3 privat. Cocokkan SHA-256 sebelum menerapkan paket pada host. Unggahan website tetap berada di volume media Docker.
2. Pertahankan nama project Compose dan volume yang sudah digunakan. Cadangkan PostgreSQL serta media, verifikasi checksum, dan siapkan image versi sebelumnya untuk rollback.
3. Validasi konfigurasi Compose, bangun image aplikasi, lalu perbarui backend dan frontend. Periksa status migrasi, healthcheck, login CMS, pengelolaan gambar, serta akses media setelah refresh.
4. Verifikasi perpanjangan otomatis sertifikat produksi dan pengiriman email melalui relay SMTP. Keduanya masih **Pending**, bersama verifikasi rotasi secret historis pada semua lingkungan yang pernah memakainya. [Panduan produksi dan rollback](backend/README.md#persiapan-produksi-dan-verifikasi-https) · [Tindak lanjut audit](AUDIT_REPORT_FINAL.md)

Rujukan akademik tersedia pada [ketentuan deployment Tugas 2](https://github.com/tif1336/2026-tugas2-membangun-website-prm-aum-dengan-drf#bagian-d--deployment-dan-domain).

## Domain, registrar, DNS, dan URL publik

| Informasi               | Nilai                                                                                                                                                                           |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Domain utama            | `mimpk-wirogunan.xyz`                                                                                                                                                           |
| Registrar               | Hostinger                                                                                                                                                                       |
| Sertifikat HTTPS        | Let's Encrypt untuk domain utama. Verifikasi HTTPS pada `www` masih **Pending**.                                                                                                |
| Origin frontend dan API | `https://mimpk-wirogunan.xyz`                                                                                                                                                   |
| Platform                | Satu AWS EC2 menjalankan frontend, backend, dan PostgreSQL dengan Docker Compose. Jalur internal dipakai untuk Gunicorn dan database. S3 digunakan untuk transfer paket privat. |

| Nama record DNS | Tipe  | Target atau nilai          | TTL | Verifikasi          |
| --------------- | ----- | -------------------------- | --- | ------------------- |
| `@`             | A     | `15.232.93.8` (Elastic IP) | 300 | Resolusi DNS cocok. |
| `www`           | CNAME | `mimpk-wirogunan.xyz`      | 300 | Resolusi DNS cocok. |

| Layanan     | URL publik                                                                 | Status verifikasi                                                                                                       |
| ----------- | -------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| Website     | [mimpk-wirogunan.xyz](https://mimpk-wirogunan.xyz/)                        | Tampilan diperiksa manual oleh pengguna.                                                                                |
| Login CMS   | [mimpk-wirogunan.xyz/masuk](https://mimpk-wirogunan.xyz/masuk)             | Tampilan CMS diperiksa manual oleh pengguna.                                                                            |
| API         | [mimpk-wirogunan.xyz/api/](https://mimpk-wirogunan.xyz/api/)               | **Pending** konfirmasi URL ini secara individual. Laporan enam endpoint publik HTTP `200` tidak merinci URL yang diuji. |
| Swagger     | [mimpk-wirogunan.xyz/api/docs/](https://mimpk-wirogunan.xyz/api/docs/)     | Pengguna memverifikasi respons HTTP `200` melalui `Invoke-WebRequest` pada 29 Desember 2026.                            |
| Healthcheck | [mimpk-wirogunan.xyz/api/health/](https://mimpk-wirogunan.xyz/api/health/) | Status `ok` berdasarkan pemeriksaan produksi oleh pengguna.                                                             |

Pemeriksaan DNS tercatat dari workspace. Status website, CMS, dan healthcheck di atas mengacu pada hasil pemeriksaan pengguna.

Ketentuan tugas meminta frontend di domain sendiri dengan HTTPS. Domain yang meniru nama resmi organisasi memerlukan persetujuan tertulis dari pengurus. [Ketentuan domain dosen](https://github.com/tif1336/2026-tugas2-membangun-website-prm-aum-dengan-drf#d2-domain-wajib)

## Video demonstrasi

Video demonstrasi hasil pengembangan website MIM PK Wirogunan dapat diakses melalui tautan berikut:

| Dokumentasi       | Tautan                                                                                                                 |
| ----------------- | ---------------------------------------------------------------------------------------------------------------------- |
| Website Produksi  | [MIM PK Wirogunan](https://mimpk-wirogunan.xyz/)                                                                       |
| Video Demonstrasi | [Tonton Video Demo - Google Drive](https://drive.google.com/file/d/1CTMimLqc9Ev35QPD_m7RRV6x5sgi8FAk/view?usp=sharing) |
| Slide Presentasi  | **Pending**                                                                                                            |

Ketentuan demonstrasi 5–10 menit mencakup halaman publik dan tampilan HP, Swagger, login CMS, publikasi berita bergambar, alur pesan dan validasinya, startup Docker dari folder bersih, serta konfigurasi DNS dan environment dengan nilai rahasia disamarkan.

[Ketentuan pengumpulan Tugas 2](https://github.com/tif1336/2026-tugas2-membangun-website-prm-aum-dengan-drf#yang-dikumpulkan)

## Kontribusi dan kredit

| Anggota                                          | Lingkup kontribusi                                                                                                                                                                                                                                 | PR dan commit                                                                                                                  |
| ------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| Hillary Aryodhito Juan M.Y (L200240215, kelas C) | Frontend React/Vite, meliputi halaman publik, komponen, aset, routing, klien API, serta antarmuka login dan pengelolaan konten CMS.                                                                                                                | [PR #1](https://github.com/l200240211-Rofid/2026-tugas2-mimpk-wirogunan/pull/1), **7 commit** (`f8028ce` adalah commit merge). |
| Rofid Hidayatullah (L200240211, kelas C)         | Backend Django REST Framework, meliputi model, migrasi, seed, REST API publik, API dan izin CMS, serta tes otomatis. Infrastruktur mencakup Docker Compose, Nginx, deployment AWS EC2, dan ops untuk audit, sinkronisasi, backup, serta pemulihan. | [PR #2](https://github.com/l200240211-Rofid/2026-tugas2-mimpk-wirogunan/pull/2), **8 commit** (`7177983` adalah commit merge). |

Pembagian CMS mengikuti lapisan aplikasi. Hillary mengerjakan antarmuka dan pemanggilan API dari browser. Rofid mengerjakan endpoint, aturan akses, dan penyimpanan data di server. Jumlah commit dihitung dari riwayat Git lokal masing-masing PR di luar commit merge.

- **Penggunaan ulang kode Tugas 1 atau kode pihak ketiga** — **Pending konfirmasi** untuk bagian kode, tautan repositori asal, dan lisensi.
- **Dependensi proyek** — Rujukan teknologi dan lisensi masing-masing tersedia pada proyek [Django REST Framework](https://www.django-rest-framework.org/), [React](https://react.dev/), [Vite](https://vite.dev/), dan [Lucide](https://lucide.dev/). Versi yang dipakai dicatat dalam [lockfile backend](backend/uv.lock) dan [lockfile frontend](frontend/package-lock.json).
- **Logo madrasah dan foto** — Header memakai aset logo yang dirujuk oleh situs di workspace. Izin penggunaan serta kredit lengkap logo dan foto **Pending**. Jika aset Muhammadiyah dari acuan dosen dipakai, sertakan atribusi sesuai halaman sumber dan ketentuan tugas. [Acuan logo dan atribusi](https://github.com/tif1336/2026-tugas2-membangun-website-prm-aum-dengan-drf#memilih-prmaum-dan-mengumpulkan-data)

## Dokumentasi tambahan

- [Panduan backend Django](backend/README.md)
- [Panduan frontend React](frontend/README.md)
- [Audit akhir dan status kesiapan rilis](AUDIT_REPORT_FINAL.md)
- [Runbook backup dan restore](ops/backup-mimpk.md)
- [Catatan audit dan sinkronisasi data](ops/sinkronisasi-mimpk.md)

## Disclaimer proyek akademik

Website ini dibuat untuk Tugas 2 Pemrograman Web Berbasis Framework (TIF1336), Program Studi Informatika Universitas Muhammadiyah Surakarta. Proyek ini belum menjadi website resmi MIM PK Wirogunan. Penggunaan sebagai situs resmi memerlukan persetujuan tertulis dari pihak madrasah.
