# Sinkronisasi konten MIM PK Wirogunan

## Koreksi ruang lingkup

Rencana impor awal diganti dengan rencana yang memakai filter di bawah. Audit dengan `--docker` bersifat baca saja.

| Model | Perlakuan yang diusulkan |
| --- | --- |
| Pengurus | Pertahankan 22 personel. Keluarkan Heru Nugroho, M.Pd., dari sumber impor. M. Ibnu Haris, S.Pd. tetap kepala aktif melalui `wirogunan-m-ibnu-haris-spd`. Jabatan Kepala Madrasah harus tetap menunjuk ke ID target orang tersebut. |
| Profil | Tahan `misi` yang cocok dengan seed Al-Kautsar, serta `gambar_utama` yang menampilkan gedung Al-Kautsar. Gunakan misi Wirogunan yang sudah terverifikasi atau ajukan teks resmi. Foto fallback `gedung-profil.png` yang dipakai halaman Profil menampilkan papan MIM PK Wirogunan. Verifikasi keberadaan aset tersebut dalam image Nginx sebelum mengandalkan fallback. |
| Layanan | Market Day merupakan calon penambahan. Pertahankan identitas English Club, tetapi tinjau redaksi ringkasan dan deskripsi yang sama dengan seed SDIT. Cocokkan program lain berdasarkan slug. |
| Berita | Tiga calon penambahan Wirogunan meliputi tes calon murid 2027/2028, ASAS Gasal 2026/2027, dan Milad Muhammadiyah ke-114. |
| Agenda | Keluarkan Kunjungan SD Muhammadiyah 12 Semarang, Penilaian Dekorasi Ruang Kelas, dan Pelatihan Kepenulisan Soal berdasarkan nama, tanggal WIB, dan migrasi 0007. Tinjau tujuh agenda Wirogunan. |
| Prestasi | Keluarkan enam arsip bersumber dari domain SDIT, yaitu Magelang Open Taekwondo Championship, Solo Open Sepatu Roda Kelas Pemula, UNS Open, Futsal Milad SMP Batik Surakarta, Azan Putra MAPSI, dan Kaligrafi Putri MAPSI. Cocokkan tujuh prestasi Wirogunan berdasarkan `kode_data`. |
| Tautan | Tiga tautan sumber mengarah ke Kementerian Agama, PDM Kabupaten Sukoharjo, dan Pimpinan Pusat Muhammadiyah. |
| Fasilitas | Tahan impor sumber dan penambahan record sampai rujukan Wirogunan dikonfirmasi. Semua enam record menunjuk ke penelitian tentang SDIT Al-Kautsar. Gedung Putra dan Gedung Putri merupakan calon penambahan. Perpustakaan dan Ruang UKS muncul sebagai record khusus target di simulasi migrasi. Setiap fasilitas perlu identitas dan keputusan terpisah. [Publikasi UMS yang dirujuk](https://eprints.ums.ac.id/98423/1/naspub.pdf#page=8) |
| Media | Pertahankan `profil/sekolah.png` dan `berita/Juara_Futsal_Putra.jpg` di sumber dan backup. Keduanya berasal dari Al-Kautsar dan dikeluarkan dari rencana penyalinan. |
| Pesan | Tetap di luar impor. |

Simulasi pada database SQLite kosong dengan migrasi proyek dan `inisialisasi_cms` menghasilkan jumlah yang sama dengan angka PostgreSQL yang dilaporkan. Ini memberi calon data yang belum tersedia. Hanya perbandingan dengan snapshot PostgreSQL aktual yang dapat memastikan status tiap record.

Untuk audit Docker, sinkronisasi, atau pemulihan fasilitas, atur `MIMPK_ADMIN_USERNAME` di shell jika administrator perlu dipilih secara eksplisit, misalnya `$env:MIMPK_ADMIN_USERNAME = '<USERNAME_ADMIN_OPERASIONAL>'` di PowerShell. Jika variabel kosong, pemeriksaan memilih akun hanya bila ada tepat satu superuser staf aktif. Jika akun tidak bisa dipilih atau gagal memenuhi syarat, sinkronisasi berhenti sebelum menulis konten. Ringkasan menyimpan status akun tanpa nama pengguna.

```powershell
python ops/sync_mimpk.py --docker
```

Perintah ini membuat backup serta `scope.json` dan `comparison.json`. Laporan mencatat benturan ID secara terpisah, sehingga kesamaan ID tidak menghasilkan pasangan. Cocokkan entitas berdasarkan identitas, pertahankan ID PostgreSQL untuk pasangan terkonfirmasi, dan buat ID baru untuk penambahan. Setelah seluruh ID target tersedia, petakan `pengurus_id` dan `atasan_id` dari peta masing-masing model. Konfirmasi perbedaan yang belum terselesaikan sebelum penulisan.

## Audit dan backup

Jalankan dari direktori proyek melalui PowerShell yang memiliki akses Docker.

```powershell
python ops/audit_mimpk.py --docker
```

Perintah ini hanya membaca ketiga layanan Compose proyek `mimpk-wirogunan`. Tanpa `--docker`, perintah hanya mencadangkan dan mengaudit sumber lokal. Perintah membuat satu direktori bertanggal di `backups/.env.sync-mimpk/` dan menulis SHA-256 serta ukuran setiap artefak ke `sha256.json`. Perlakukan direktori tersebut sebagai data internal. Cadangan penuh database dapat berisi hash kata sandi, token, dan pesan.

| Artefak | Pemeriksaan |
| --- | --- |
| `sqlite.sqlite3` | SQLite Backup API, `integrity_check`, `foreign_key_check` |
| `postgres.dump` | Dump format custom, daftar isi, pembacaan penuh dengan `pg_restore` tanpa koneksi database |
| `media-local.tar`, `media-docker.tar` | Daftar file, SHA-256 per file, metadata kepemilikan dan mode |
| `sqlite-content.json`, `postgres-content.json` | Semua kolom konten kecuali isi Pesan, constraint aktual, FK, validasi model, status migrasi. Snapshot target menyertakan status sequence dan sidik jari auth. |
| `comparison.json` | Calon pasangan tiap record, ID, nilai sebelum dan sesudah per kolom yang berbeda, benturan ID, record target yang belum berpasangan |
| `audit-local.json`, `audit-docker.json`, `media-comparison.json` | Referensi file dan URL, perbedaan hash media, file target yang tidak terbaca oleh Nginx, direktori yang tidak dapat ditulis Django |

Anggap backup lengkap setelah perintah sukses, arsip dan snapshot keduanya ada, serta checksum cocok. Catat dan tangani hasil audit yang ambigu sebelum meminta persetujuan untuk menulis. Untuk uji pemulihan, muat dump ke database PostgreSQL sementara yang terisolasi dan bandingkan snapshotnya dengan snapshot target. Gunakan salinan volume media terpisah. Pada hari pelaksanaan, koordinasikan jeda penulisan CMS dan unggahan agar backup DB, snapshot, dan arsip media konsisten. Ulangi backup bila ada perubahan sejak audit.

## Identitas dan relasi

| Model | Dasar pencocokan dan aturan |
| --- | --- |
| Profil | ID tunggal 1, dijaga oleh `profil_hanya_satu`. Perbarui baris yang ada. |
| Pengurus | `kode_data` unik jika terisi. Nama unik di kedua sisi hanya calon pasangan untuk entri tanpa kode. Indeks unik parsial membatasi kepala madrasah aktif ke satu orang. |
| JabatanOrganisasi | Nama dan urutan sebagai calon pasangan. Tautkan `pengurus_id` ke ID target melalui peta Pengurus. FK Pengurus nullable dengan `SET_NULL`, FK `atasan_id` nullable dengan `PROTECT`. Isi relasi atasan setelah seluruh ID jabatan target tersedia dan periksa siklus. |
| HeroSlide | `file_publik`, atau judul dan urutan sebagai petunjuk pencocokan. |
| Layanan, Berita, Fasilitas | `slug` unik. Pertahankan slug SQLite yang disetujui sebagai URL kanonis. Nama atau judul membantu mendeteksi slug yang berubah. |
| Agenda | Nama sebagai calon pasangan. Periksa periode dan jadwal ketika nama berulang. |
| Tautan | URL dan nama sebagai petunjuk. |
| Prestasi | `kode_data` unik jika terisi. Cocokkan entri lama dari judul, peserta, kompetisi, dan peringkat. Pertahankan status arsip. |
| FotoGaleriFasilitas | `slug` unik dengan `file_publik` sebagai petunjuk tambahan. Galeri berdiri sendiri tanpa FK ke Fasilitas. |
| Pesan | Tahan keduanya sampai ada persetujuan khusus. Snapshot hanya memuat indikator klasifikasi untuk SQLite dan sidik jari agregat untuk PostgreSQL. |

Semua model selain Profil memakai ID otomatis. Nama, judul, urutan, dan URL tanpa constraint unik hanya digunakan untuk menemukan calon pasangan. ID yang sama perlu bukti identitas. Tinjau perbedaan slug dan kode data, kandidat berganda, record target yang belum berpasangan, serta record yang menempati ID calon record baru. Ringkasan harus menyebutkan perubahan, penambahan, konflik, dan record khusus target. Siapkan satu peta yang disetujui dari ID SQLite ke ID target per model.

## Pelaksanaan setelah persetujuan

```powershell
python ops/sync_mimpk.py --apply
```

Perintah membuat dan memvalidasi cadangan, membandingkan identitas dengan PostgreSQL, menjalankan transaksi, lalu memverifikasi kesehatan dan konten setelah restart backend dan frontend. Fasilitas serta Pesan dipertahankan. `result.json` dan `report.json` mencatat hasil sebelum verifikasi restart dan diperbarui setelah verifikasi selesai.

1. Verifikasi checksum backup, pastikan PostgreSQL dan SQLite sudah pada migrasi yang sama, dan ulangi pembandingan bila snapshot telah berubah. Jalankan prosedur pada salinan PostgreSQL dan media untuk menguji rencana final.
2. Bandingkan file volume menurut path dan SHA-256. Pertahankan file identik dan file khusus target. Untuk benturan path dengan isi berbeda, siapkan nama baru deterministik berdasarkan hash dan masukkan perubahan path ke peta yang disetujui. Validasi path relatif serta tolak path yang keluar dari media, symlink, atau file khusus. Stage file dan cek hash sebelum publikasi. Publikasikan tiap file dengan operasi atomik tanpa overwrite. File dan direktori baru milik UID/GID Django `10001:10001`, dengan mode `0644` dan `0755`. Pastikan Django dapat menulis direktori unggahan dan proses `nginx` bisa membaca file melalui mount read-only. Tinjau perbaikan izin direktori yang sudah ada secara spesifik.
3. Jalankan impor pada koneksi yang telah dipastikan PostgreSQL proyek ini, di satu transaksi Django. Kunci tabel konten yang akan diubah untuk mencegah perubahan bersamaan, gunakan batas waktu tunggu lock, dan ulangi cek snapshot target sebelum penulisan. Gunakan daftar izin eksplisit berisi 11 model konten. Perbarui ID target yang berpasangan. Untuk record baru, gunakan ID otomatis PostgreSQL dan simpan hasilnya ke peta FK. Pertahankan record khusus target sampai ada keputusan per record. Hentikan transaksi bila ada konflik slug, kode data, kepemimpinan aktif, atau peta relasi yang tidak bisa diselesaikan. Lakukan urutan perubahan yang menghindari tumpang tindih kepala aktif. Terapkan FK organisasi dengan dua tahap. Pertahankan status, tanggal, flag arsip, serta nilai semua kolom sumber yang disetujui.
4. Periksa ID maksimum dan nilai berikutnya untuk semua sequence tabel konten sebelum insert dan lagi sebelum commit. Jika sequence tertinggal, naikkan dengan `ALTER SEQUENCE ... RESTART WITH ...` dalam transaksi yang sama, memakai nilai berikutnya yang lebih besar dari ID maksimum dan menjaga sequence yang sudah lebih maju. Pastikan constraint aktual dan FK lolos sebelum commit. Cocokkan hasil terhadap setiap record sumber setelah menerapkan peta ID dan peta path media. Batalkan transaksi bila ada perbedaan tak terduga. Batasi ruang lingkup tulis ke tabel dan sequence konten yang disetujui. Backup SQLite penuh tidak dipakai sebagai sumber tabel auth, grup, permission, session, atau token.
5. Media dan PostgreSQL memiliki batas transaksi berbeda. Sediakan file baru sebelum commit DB agar referensi baru langsung valid. Jika transaksi DB gagal, pertahankan file yang sudah dipublikasikan dan catat file baru yang belum dirujuk. Percobaan ulang mengenali file dengan hash yang sama. Jika diperlukan pemulihan setelah commit, gunakan dump di database terisolasi sebagai sumber pemulihan tabel konten dengan perubahan terkontrol.

## Penerimaan sesudah sinkronisasi

- Jalankan audit ulang dan bandingkan seluruh nilai yang telah dinormalisasi terhadap rencana final, termasuk slug, status, tanggal UTC, JSON, FK dengan ID yang telah dipetakan, serta path media. Simpan perbandingan sebelum dan sesudah.
- Cocokkan sidik jari akun, grup, permission dan relasinya serta status Pesan sebelum dan sesudah. Pastikan akun `<USERNAME_ADMIN_OPERASIONAL>` masih superuser aktif dan login berhasil. Jalankan pengujian login tanpa mencatat kredensial atau token.
- Buka URL unggahan dan aset frontend yang dirujuk melalui Nginx. Bandingkan status HTTP, tipe konten, dan hash isi agar respons SPA 200 tidak tersalahartikan sebagai gambar. Periksa URL eksternal yang dipakai sebagai tautan serta URL media yang dirender API.
- Di salinan PostgreSQL hasil restore, uji tambah lewat endpoint dashboard dengan peran staf yang benar. Gunakan data uji draf dan cek ID baru melewati ID maksimum sebelumnya. Uji jalur dengan slug dan tanpa slug, relasi FK bila relevan, serta unggahan lewat user Django non-root. Untuk pemeriksaan pada layanan aktif, lakukan uji tulis di transaksi yang di-rollback, dengan persetujuan tahap pelaksanaan. Sequence dapat memiliki celah dari uji rollback.
- `start-docker.sh` menjalankan migrasi tertunda lalu `inisialisasi_cms`. Inisialisasi memakai `get_or_create` untuk Profil ID 1 dan grup Pengurus Madrasah, serta hanya memasang izin awal ketika grup baru dibuat. Verifikasi migrasi tertunda kosong dan bandingkan snapshot konten serta sidik jari auth setelah restart terkontrol pada salinan. Pada layanan aktif, lakukan verifikasi restart hanya dalam jadwal yang disetujui.
