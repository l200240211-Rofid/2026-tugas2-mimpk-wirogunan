# Pembaruan CMS MIM PK Wirogunan di EC2

Jalankan prosedur ini setelah pihak madrasah menyetujui jadwal. Gunakan nama project Compose, file environment, volume, dan konfigurasi reverse proxy yang sudah dipakai oleh instalasi MIM PK Wirogunan. Catat ID image backend dan frontend saat ini. Simpan masing-masing image dengan tag cadangan atau ekspor keduanya ke penyimpanan privat untuk rollback.

## Siapkan patch dari salinan yang disanitasi

1. Mulai dari salinan deployment yang telah disanitasi dan cocok dengan versi produksi. Salin perubahan CMS, serializer, view, dan frontend dari daftar perubahan. Masukkan migrasi `0023_visibilitas_gambar_cms.py` dan `0024_default_db_visibilitas_gambar.py`.
2. Terapkan hanya penambahan field `gambar_disembunyikan` beserta default Python dan database pada model `Profil`, `JabatanOrganisasi`, `Layanan`, dan `Fasilitas` di salinan yang disanitasi. Pertahankan default netral lain yang sudah ada. Gunakan aset publik, seed, migration sebelumnya, dan konfigurasi produksi milik salinan tersebut.
3. Periksa diff terhadap salinan bersih. Paket patch hanya memuat source dan migrasi terkait. Saring `.env`, secret, data lokal, dump, media, foto tanpa izin, dan artefak pengujian. Verifikasi daftar isi serta SHA-256 setelah membuat arsip. Simpan paket versi sebelumnya untuk rollback.
4. Jalankan pemeriksaan Django, migrasi, tes backend, lint, build frontend, serta validasi Compose pada salinan tersebut. Gunakan project Compose dan volume staging terpisah untuk latihan restore dan uji alur CMS sebelum menyentuh produksi.

## Cadangkan PostgreSQL dan media

Jadwalkan jeda penulisan, termasuk unggahan dan formulir publik. Hentikan penulis aplikasi selama mengambil cadangan yang sepasang. Basis data tetap berjalan untuk `pg_dump`. Tentukan nama volume media dari mount container backend untuk project yang benar. Gunakan direktori backup privat dan terenkripsi di luar direktori aplikasi.

~~~bash
# Isi variabel ini dari konfigurasi dan mount produksi yang sudah diperiksa.
: "${PROJECT:?}" "${ENV_FILE:?}" "${BACKUP_DIR:?}" "${MEDIA_VOLUME:?}"
dc=(docker compose --env-file "$ENV_FILE" -f compose.yaml -f compose.production.yaml -p "$PROJECT")
umask 077
set -euo pipefail
"${dc[@]}" stop backend
"${dc[@]}" exec -T db sh -ec 'export PGPASSWORD="$POSTGRES_PASSWORD"; exec pg_dump -Fc -U "$POSTGRES_USER" "$POSTGRES_DB"' > "$BACKUP_DIR/postgres.dump"
docker run --rm --network none --mount "type=volume,src=$MEDIA_VOLUME,dst=/snapshot,readonly" alpine tar -C /snapshot -cf - . > "$BACKUP_DIR/media.tar"
"${dc[@]}" exec -T db pg_restore --list < "$BACKUP_DIR/postgres.dump" > "$BACKUP_DIR/postgres-toc.txt"
tar -tf "$BACKUP_DIR/media.tar" > "$BACKUP_DIR/media-toc.txt"
(cd "$BACKUP_DIR" && sha256sum postgres.dump media.tar > SHA256SUMS && sha256sum -c SHA256SUMS)
~~~

Uji restore database dan media ke volume staging. Pastikan unggahan yang dirujuk dapat dibaca dan kepemilikan file tetap sesuai. Snapshot EBS dapat melengkapi dump dan arsip media. Untuk snapshot yang konsisten, koordinasikan jeda penulisan terlebih dahulu. [Panduan snapshot Amazon EBS](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-creating-snapshot.html)

## Perbarui container tanpa mengganti volume

Validasi Compose memakai konfigurasi produksi yang sama. Build backend dan frontend memakai salinan yang disanitasi. Setelah backup terverifikasi, terapkan hanya container aplikasi.

~~~bash
"${dc[@]}" config --quiet
"${dc[@]}" build backend frontend
"${dc[@]}" up -d --no-deps --wait backend frontend
"${dc[@]}" exec -T backend python manage.py showmigrations website
~~~

Startup backend menjalankan migrasi. Pastikan `0023` dan `0024` tercatat sebagai terpasang. Migrasi `0024` menetapkan default SQL array kosong pada empat kolom visibilitas. Setelah backend dan frontend sehat, verifikasi login, tampilnya daftar slider, halaman profil, pesan, unduhan brosur, dan placeholder saat gambar tidak tersedia. Lakukan pengujian tulis serta restart terlebih dahulu di staging. Pertahankan volume PostgreSQL dan media produksi.

## Rollback

1. Hentikan penulisan jika kesehatan layanan atau verifikasi publik gagal. Catat pesan error dan simpan snapshot diagnostik privat.
2. Gunakan kembali image backend dan frontend sebelumnya melalui override Compose pada project yang sama. Pastikan tag image rollback telah tersedia, lalu jalankan `up -d --no-deps --no-build --wait backend frontend` dengan override itu. Pertahankan migrasi `0023` dan `0024` saat rollback image. Image sebelum `0023` tidak mengirim kolom visibilitas saat menyisipkan record, sehingga membutuhkan default SQL dari `0024` jika kolom tetap terpasang. Buktikan skenario ini di staging, lalu periksa gambar lama yang mungkin muncul pada UI sebelum membuka akses kembali.
3. Jika pemulihan data diperlukan, pulihkan dump dan media yang berpasangan ke volume terpisah. Verifikasi hasilnya sebelum mengalihkan aplikasi. Pertimbangkan data yang masuk sesudah waktu backup sebelum memilih snapshot pemulihan.
