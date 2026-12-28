# Backend MIM PK Wirogunan

Backend memakai Python 3.13, Django REST Framework, dan PostgreSQL di Docker. SQLite dapat dipakai untuk pengembangan tanpa Docker. Jangan gunakan SQLite sumber untuk pengujian pemulihan.

## Development tanpa Docker

Dari `backend`, salin `.env.example` ke `.env` dan isi `SECRET_KEY` acak untuk development. `DATABASE_URL` kosong memilih SQLite lokal. Jika SQLite yang ada berisi konten penting, gunakan salinan atau database baru untuk percobaan.

```powershell
uv sync --locked
uv run --locked python manage.py migrate
uv run --locked python manage.py inisialisasi_cms
uv run --locked python manage.py runserver
```

Untuk Docker lokal gunakan [petunjuk Compose](../README.md#docker-compose). Startup Docker menjalankan migrasi, inisialisasi CMS, dan `collectstatic`, lalu menjalankan Gunicorn dengan UID/GID `10001:10001`. Media dan PostgreSQL memakai volume persisten. Nginx membaca volume media dengan akses baca saja.

## CMS dan seed

Masuk melalui `/masuk` dengan akun staf aktif dan izin model yang sesuai. Profil, kontak, SPMB dan pengaturan umum memakai izin terpisah. Superuser dapat mengelola pengguna dan grup. Login CMS menukar kredensial dengan token, dan logout mencabut token tersebut. Django Admin memakai sesi dengan perlindungan CSRF.

CMS R2 menyediakan editor Slider Beranda untuk judul, subjudul, urutan, status aktif, dan gambar setiap slide. Sambutan serta Visi dan Misi tersedia sebagai menu terpisah dan menyimpan perubahan pada profil yang sama. Formulir gambar mendukung pratinjau sebelum simpan, unggah, penggantian, dan penghapusan. Penghapusan mengosongkan referensi gambar serta mencegah gambar bawaan tampil kembali. Record dan file fisik tetap tersimpan.

Pada database baru, migrasi menyiapkan katalog publik. Setelah migrasi, `inisialisasi_cms` membuat profil dan grup dasar lewat `get_or_create`. Saat keduanya baru dibuat, inisialisasi melengkapi katalog dan media awal. Profil memuat Tahun Berdiri (2015), Siswa (294), Pendidik (23), dan Tenaga Kependidikan (2). Visi, misi, dan sejarah memakai teks Wirogunan dari migrasi `0020_data_awal_cms`. Selayang Pandang tetap tampil di beranda, sementara `tentang` dikosongkan agar narasi sejarah tidak tampil dua kali pada halaman Profil.

Teks sambutan dan kontak resmi memakai data publik terpilih dari snapshot produksi 29 Desember 2026. Nama dan gelar personel serta relasi struktur mengikuti migrasi `0013` dan `0020`. Gelar bawaan sudah menjadi bagian dari nama tampilan, sehingga kolom gelar terpisah kosong. Nama Ketua PRM memakai nilai bawaan profil. Deskripsi prestasi mengikuti data Wirogunan dari migrasi `0009`. Berkas snapshot dan potret personal berada di luar seed. Label ilustrasi galeri mengikuti aset yang sudah ada di Git. Halaman dan Aktivitas tetap berlabel ilustrasi.

Build Compose mengambil foto profil, Selayang Pandang, gambar Tahfidz dan Qur'an Camp, kedua brosur, serta sampul berita dari `frontend/public`. Django menyiapkan berkas yang perlu dirujuk oleh API di volume media lokal. Slider, galeri, dan poster prestasi menggunakan referensi langsung ke aset bawaan. `seed_berita` dapat dijalankan tersendiri pada data yang telah dicadangkan. Perintah hanya membuat tiga slug awal yang belum ada dan menjaga suntingan CMS pada berita yang sudah ada. `seed_data` adalah arsip SDIT Al-Kautsar, dilarang di produksi, dan tidak dipanggil oleh startup.

Restart Compose mempertahankan profil yang sudah ada, termasuk suntingan CMS berupa teks kosong, `null`, atau angka `0`. Clone Git membawa kode, aset yang dilacak, dan data awal yang didefinisikan di repositori. Perubahan CMS produksi tersimpan di database dan volume media produksi sehingga tidak ikut saat melakukan `git clone`.

Unggah foto personal resmi melalui CMS agar berkas berada di `potret-cms/`. Unggah sampul berita, gambar fasilitas, logo, dan brosur dari modul masing-masing. Saat `DEBUG=False`, Nginx melayani `/media/` dari volume yang sama. Dokumentasi API tersedia melalui `/api/docs/`.

## Migrasi CMS R2 dan kompatibilitas rollback

| Migrasi | Dampak pada skema |
| --- | --- |
| `0023_visibilitas_gambar_cms` | Menambah kolom JSON `gambar_disembunyikan` pada `Profil`, `JabatanOrganisasi`, `Layanan`, dan `Fasilitas` untuk menyimpan pilihan menyembunyikan gambar bawaan. |
| `0024_default_db_visibilitas_gambar` | Menetapkan default SQL `'[]'::jsonb` pada keempat kolom di PostgreSQL. Default Python `list` tetap tersedia untuk ORM. |

Pertahankan kedua migrasi saat mengganti container dengan image backend sebelum `0023`. Image lama tidak menyertakan kolom visibilitas dalam operasi `INSERT`, sehingga PostgreSQL memakai default SQL dari `0024`. Uji rollback di staging mengonfirmasi pembuatan record untuk keempat model dan healthcheck image lama.

## Environment

| Variabel | Penggunaan |
| --- | --- |
| `DJANGO_ENV`, `DEBUG` | Compose dasar memakai mode development. Overlay menetapkan mode production dan Django memaksa `DEBUG=False`. |
| `DJANGO_SECRET_KEY` / `SECRET_KEY` | Compose membaca `DJANGO_SECRET_KEY` dan memasukkannya sebagai `SECRET_KEY`. Django langsung memakai `SECRET_KEY`. Gunakan nilai acak yang berbeda antar lingkungan. |
| `POSTGRES_PASSWORD`, `DATABASE_URL` | Gunakan password volume PostgreSQL yang benar. `DATABASE_URL` tersedia untuk Django langsung. Produksi mensyaratkan PostgreSQL. |
| `DJANGO_ALLOWED_HOSTS`, `DJANGO_PUBLIC_HOST` | Allowlist lokal dapat diatur lewat `DJANGO_ALLOWED_HOSTS` di Compose. Produksi menerima satu domain melalui `DJANGO_PUBLIC_HOST` tanpa skema atau port. |
| `DJANGO_CSRF_TRUSTED_ORIGINS`, `DJANGO_CORS_ALLOWED_ORIGINS` | Opsi Compose berupa daftar dipisahkan koma. Origin HTTPS domain utama otomatis dipercaya untuk CSRF. CORS produksi boleh kosong untuk penggunaan API same-origin. |
| `DJANGO_TLS_DIR`, `DJANGO_HSTS_SECONDS` | Direktori host privat untuk `fullchain.pem` dan `privkey.pem`. HSTS mengikat domain secara default selama satu hari. |
| `DJANGO_SMTP_HOST`, `DJANGO_SMTP_PORT`, `DJANGO_SMTP_SECURITY`, `DJANGO_FROM_EMAIL` | Relay riil, port opsional, `starttls` atau `tls`, dan alamat pengirim terverifikasi. |
| `DJANGO_SMTP_USER`, `DJANGO_SMTP_PASSWORD` | Isi keduanya jika relay mewajibkan autentikasi. Biarkan keduanya kosong untuk relay yang mengizinkan koneksi dari host aplikasi. |
| `DJANGO_MEDIA_ROOT`, `DJANGO_MEDIA_URL` | Compose memasang lokasi tulis Django pada `/srv/media` dan menyajikan URL publik `/media/`. |
| `PORT_WEB`, `DJANGO_DEBUG`, `DJANGO_SECURE_COOKIES`, `DJANGO_SECURE_SSL_REDIRECT`, `DJANGO_TRUST_PROXY_HTTPS` | Opsi Compose lokal. Overlay produksi menerapkan kebijakan HTTPS sendiri. |

Buat kunci acak dengan `python -c "import secrets; print(secrets.token_urlsafe(64))"` di terminal privat. Simpan `.env` atau `.env.production` di host yang berwenang dan gunakan `docker compose config --quiet` agar konfigurasi lengkap tidak tampil.

## Persiapan produksi dan verifikasi HTTPS

Gunakan host staging tersendiri terlebih dahulu. Ajukan DNS untuk domain yang benar, siapkan sertifikat beserta rantai dan key dari CA yang dipercaya, dan salin `.env.production.example` ke `.env.production`. Overlay dirancang untuk Nginx yang **langsung mengakhiri TLS**, dengan Gunicorn dan PostgreSQL hanya di jaringan Compose. Konfigurasi ini perlu disesuaikan dan diuji terpisah jika ada CDN atau reverse proxy lain yang mengakhiri TLS.

```bash
dc=(docker compose --env-file .env.production -f compose.yaml -f compose.production.yaml -p "<proyek-staging>")
"${dc[@]}" config --quiet
"${dc[@]}" run --rm --no-deps backend python manage.py check --deploy
```

Setelah backend staging berjalan, validasi `nginx -t` pada frontend yang sudah merender template. Dari klien tepercaya, periksa TLS untuk domain staging, HTTP yang dialihkan ke HTTPS, HTTPS yang tidak berulang redirect, `Strict-Transport-Security`, dan cookie sesi serta CSRF dengan atribut `Secure`. Uji permintaan ke host yang tidak dikenal dan pastikan port Gunicorn serta PostgreSQL tidak dipublikasikan. Nginx mengganti header forwarded berdasarkan koneksinya sendiri. Jangan meneruskan header skema atau IP dari jaringan yang belum diverifikasi. HSTS mencakup domain situs saja. Kebijakan subdomain dan preload perlu penilaian domain terpisah.

Periksa pengiriman SMTP menggunakan alamat penerima yang berwenang setelah relay riil disiapkan. Dokumentasi API dan `check --deploy` tidak membuktikan kemampuan pengiriman. Login CMS dan Django Admin memiliki pembatasan di Nginx secara bersama lintas worker, dan formulir Kontak memiliki pembatasan terpisah. Uji respons 429 di staging.

### Hasil staging dan produksi

| Lingkungan | Hasil berdasarkan laporan pengguna |
| --- | --- |
| AWS staging | **46 tes PostgreSQL lulus tanpa error dalam 81,497 detik**. Migrasi `0001`–`0024` berhasil diterapkan. |
| Produksi | Deployment berhasil pada AWS EC2 di Region Asia Pacific (Jakarta), `ap-southeast-3`. Migrasi `0001`–`0024` berhasil diterapkan. |

Suite PostgreSQL dijalankan di staging terisolasi. [Rincian hasil pengujian](../README.md#hasil-pengujian)

## Cadangan, pemulihan, dan rollback

1. Pastikan nama Compose dan volume yang akan dicadangkan sesuai target. Koordinasikan jeda perubahan CMS dan unggahan agar backup media konsisten dengan snapshot database. Simpan cadangan di direktori privat di luar repositori. File dump dapat berisi akun, hash kata sandi, token, dan pesan.
2. Pada host Linux, buat dump custom dan arsip media secara baca saja. `dc` harus menunjuk ke proyek yang sedang dicadangkan dan `backup` harus merupakan direktori cadangan privat yang sudah dibuat.

   ```bash
   "${dc[@]}" exec -T db sh -ec 'export PGPASSWORD="$POSTGRES_PASSWORD"; exec pg_dump -Fc -U "$POSTGRES_USER" "$POSTGRES_DB"' > "$backup/postgres.dump"
   "${dc[@]}" exec -T backend tar -C /srv/media -cf - . > "$backup/media.tar"
   "${dc[@]}" exec -T db pg_restore --list < "$backup/postgres.dump"
   sha256sum "$backup/postgres.dump" "$backup/media.tar" > "$backup/sha256.txt"
   ```

   Untuk Compose lokal di Windows, gunakan [skrip backup di luar Git dan panduan restore staging](../ops/backup-mimpk.md). Gunakan mekanisme backup SQLite yang konsisten dengan WAL untuk database sumber.
3. Uji restore pada proyek yang terpisah dengan volume baru. Jalankan hanya layanan DB staging dahulu. Sebelum migrasi atau startup backend, pulihkan ke database staging kosong memakai `pg_restore --no-owner --single-transaction --exit-on-error -U <pengguna-staging> -d <database-staging>`. Salin arsip media ke volume staging baru dengan UID/GID Django yang dapat menulis dan Nginx yang dapat membaca. Verifikasi isi per record, izin akun, media, healthcheck, dan hasil setelah restart.
4. Catat tag atau ID image rilis dan status migrasi sebelum pengalihan. Jika regresi hanya ada pada aplikasi dan skema kompatibel, gunakan kembali image sebelumnya. Jika skema atau data perlu dipulihkan, pindah ke database dan media hasil restore yang sudah diverifikasi pada volume terpisah. Pertahankan data dan volume target aktif sampai keputusan pengalihan disetujui. Jangan gunakan `flush`, `down -v`, atau restore penuh ke database berisi data.

Pemulihan data dari SQLite ke proyek yang sudah berjalan harus dicocokkan berdasarkan identitas record dan ditinjau per model. Pertahankan akun PostgreSQL, izin, dan referensi CMS. Seed historis Al-Kautsar, sesi, token, dan Pesan tidak menjadi bagian impor konten.

Backup database dan media produksi berhasil serta seluruh checksum backup berhasil diverifikasi. Restore database dan media di staging berhasil. **Uji full restore dari backup produksi masih Pending** karena belum dilakukan secara terpisah.
