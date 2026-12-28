# Backup akhir MIM PK Wirogunan

Jalankan perintah berikut dari akar proyek di PowerShell yang memiliki akses ke Docker Engine. Gunakan folder lokal privat di luar Git. Jika memungkinkan, koordinasikan jeda penulisan CMS dan unggahan sepanjang proses agar snapshot database dan arsip media mewakili waktu yang berdekatan.

```powershell
python ops/backup_mimpk_docker.py --backup-dir '<DIREKTORI_BACKUP_PRIVAT_DI_LUAR_REPOSITORI>'
```

Skrip memeriksa container dan mount volume dari proyek `mimpk-wirogunan` yang sedang berjalan. Dump custom dan tar media ditulis langsung sebagai berkas biner. Volume media dibaca seluruhnya, termasuk direktori tersembunyi dan unggahan yang sedang tidak dirujuk oleh CMS. Semua operasi terhadap proyek aktif bersifat baca saja.

Setiap backup memiliki folder bertanggal dengan berkas berikut.

| Berkas | Isi |
| --- | --- |
| `postgres-<waktu>.dump` | Dump custom PostgreSQL yang juga berisi data akun, termasuk akun `<USERNAME_ADMIN_OPERASIONAL>`. |
| `postgres-toc-<waktu>.txt` | Daftar objek dari `pg_restore --list`. |
| `media-docker-<waktu>.tar` | Arsip seluruh isi volume media dengan metadata file. |
| `verifikasi-<waktu>.json` | Nama volume, ukuran dalam byte, SHA-256, jumlah file media, dan status verifikasi. |

Hanya gunakan backup dengan laporan verifikasi yang lengkap. Laporan dibuat setelah dump dapat didaftar dan dibaca penuh secara offline oleh `pg_restore`, dan arsip media dapat dibaca hingga akhir. Simpan dump secara privat karena dapat memuat hash sandi, token, dan pesan.

## Restore ke proyek staging yang terpisah

Gunakan Bash untuk contoh di bawah. Pilih nama Compose staging baru dan volume kosong yang terpisah dari proyek `mimpk-wirogunan`. Isi path `dump` dan `arsip` dari laporan verifikasi, lalu cocokkan SHA-256 dengan `sha256sum "$dump" "$arsip"`. Pastikan PostgreSQL staging kompatibel dengan versi sumber. Siapkan image backend dan environment staging yang benar. Jalankan hanya database staging sebelum restore, sehingga startup Django belum membuat tabel.

```bash
stage='<nama-proyek-staging-baru>'
dump='<path-absolut-postgres-dump>'
arsip='<path-absolut-media-tar>'
dc=(docker compose -p "$stage")

"${dc[@]}" up -d db
# Tunggu healthcheck PostgreSQL staging berhasil.
"${dc[@]}" exec -T db sh -ec '
  export PGPASSWORD="$POSTGRES_PASSWORD"
  jumlah=$(psql -X -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -At -c "SELECT count(*) FROM information_schema.tables WHERE table_schema = '\''public'\''")
  test "$jumlah" = 0
  exec pg_restore --no-password --no-owner --single-transaction --exit-on-error -U "$POSTGRES_USER" -d "$POSTGRES_DB"
' < "$dump"

"${dc[@]}" run --rm --no-deps -T --user 0:0 --entrypoint sh backend -ec '
  test -d /srv/media
  test -z "$(ls -A /srv/media)"
  exec tar --numeric-owner -xpf - -C /srv/media
' < "$arsip"
```

Sebelum memulai layanan staging, pastikan portnya tidak bertabrakan dengan situs aktif. Verifikasi jumlah dan isi record, login akun dengan kredensial aslinya, serta URL media dari staging. Cocokkan file contoh dengan hash dari arsip dan pastikan proses Django dapat menulis unggahan serta Nginx dapat membacanya. Lakukan pengujian restart hanya terhadap staging. Restore di atas tidak dijalankan dalam proses backup.
