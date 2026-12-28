from io import BytesIO
from secrets import token_urlsafe
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.management import call_command
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import connection
from django.db.migrations.loader import MigrationLoader
from django.test import override_settings
from PIL import Image
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import Berita, Fasilitas, FotoGaleriFasilitas, HeroSlide, JabatanOrganisasi, Layanan, Pengurus, Prestasi, Profil


def foto_uji(name):
    buffer = BytesIO()
    Image.new("RGB", (12, 12), "blue").save(buffer, "PNG")
    return SimpleUploadedFile(name, buffer.getvalue(), "image/png")


class CMSRollbackSchemaTest(APITestCase):
    def test_model_sebelum_0023_bisa_insert_tanpa_kolom_visibilitas(self):
        old_apps = MigrationLoader(connection).project_state(
            [("website", "0022_katalog_fasilitas_wirogunan")]
        ).apps
        entries = (
            (Profil, {"nama": "Profil uji", "nama_singkat": "Uji", "jenis": "pendidikan"}),
            (JabatanOrganisasi, {"nama": "Jabatan uji"}),
            (Layanan, {"nama": "Program uji", "slug": "uji-rollback-program", "ringkasan": "Uji", "deskripsi": "Uji"}),
            (Fasilitas, {"nama": "Fasilitas uji", "slug": "uji-rollback-fasilitas", "deskripsi": "Uji", "sumber": "https://example.org"}),
        )
        for model, fields in entries:
            with self.subTest(model=model.__name__):
                old_model = old_apps.get_model("website", model.__name__)
                record = old_model.objects.create(**fields)
                self.assertEqual(model.objects.get(pk=record.pk).gambar_disembunyikan, [])


class CMSIntegrationTest(APITestCase):
    def setUp(self):
        self.secret = token_urlsafe()
        user = get_user_model()
        self.admin = user.objects.create_superuser(username=token_urlsafe(8), password=self.secret)
        self.staf = user.objects.create_user(username=token_urlsafe(8), is_staff=True, password=self.secret)
        self.profil = Profil.objects.create(nama="MIM PK Wirogunan", nama_singkat="MIM PK Wirogunan", jenis="pendidikan")

    def login(self, user):
        token = Token.objects.get_or_create(user=user)[0].key
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        return token

    def test_izin_per_aksi_dan_isolasi_pesan(self):
        for path in ("profil", "struktur", "guru-karyawan", "program", "fasilitas", "galeri-fasilitas",
                     "prestasi", "agenda", "spmb", "kontak", "tautan", "pengaturan", "hero",
                     "akun", "pengguna", "grup", "izin", "berita", "pesan"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(f"/api/kelola/{path}/").status_code, 401)

        self.staf.user_permissions.add(*Permission.objects.filter(
            content_type__app_label="website", codename__in=["view_berita", "kelola_spmb"],
        ))
        self.login(self.staf)
        self.assertEqual(self.client.get("/api/kelola/berita/").status_code, 200)
        self.assertEqual(self.client.post("/api/kelola/berita/", {}, format="json").status_code, 403)
        self.assertEqual(self.client.get("/api/kelola/pesan/").status_code, 403)
        self.assertEqual(self.client.get("/api/kelola/pengguna/").status_code, 403)
        self.assertEqual(self.client.patch("/api/kelola/spmb/", {"tahun_spmb": "2028/2029"}, format="json").status_code, 200)
        self.assertEqual(self.client.patch("/api/kelola/profil/", {"nama": "Ubah"}, format="json").status_code, 403)
        summary = self.client.get("/api/kelola/ringkasan/").data
        self.assertIsNone(summary["pesan_baru"])
        self.assertEqual(summary["pesan_terbaru"], [])
        self.assertEqual(self.client.get("/api/pesan/").status_code, 405)

    def test_crud_katalog_dan_sinkronisasi_publik(self):
        self.login(self.admin)
        resources = [
            ("guru-karyawan", "pengurus", {"nama": "Personel uji", "jabatan": "Guru", "kategori": "guru"}, "nama", {"aktif": False}),
            ("program", "layanan", {"nama": "Program uji", "ringkasan": "Ringkasan", "deskripsi": "Deskripsi"}, "nama", {"aktif": False}),
            ("fasilitas", "fasilitas", {"nama": "Fasilitas uji", "deskripsi": "Deskripsi", "kategori": "gedung", "sumber": "https://example.org"}, "nama", {"aktif": False}),
            ("prestasi", "prestasi", {"judul": "Prestasi uji", "peringkat": "Juara", "sumber": "https://example.org", "peserta": "Nama internal"}, "judul", {"terbit": False}),
            ("agenda", "agenda", {"nama_kegiatan": "Agenda uji", "status": "tentatif"}, "nama_kegiatan", {"diarsipkan": True}),
            ("tautan", "tautan", {"nama": "Tautan uji", "url": "https://example.org"}, "nama", None),
            ("galeri-fasilitas", "galeri-fasilitas", {"slug": "galeri-uji", "caption": "Foto uji"}, "caption", None),
            ("struktur", "struktur", {"nama": "Jabatan uji"}, "nama", {"aktif": False}),
        ]
        for endpoint, publik, payload, field, hidden in resources:
            with self.subTest(endpoint=endpoint):
                base = f"/api/kelola/{endpoint}/"
                created = self.client.post(base, payload, format="json")
                self.assertEqual(created.status_code, 201, created.data)
                ident = created.data["id"]
                daftar = self.client.get(base, {"search": "uji"}).data
                self.assertIn(ident, [item["id"] for item in daftar["results"]])
                detail = base + f"{ident}/"
                response = self.client.patch(detail, {field: "Nama baru"}, format="json")
                self.assertEqual(response.status_code, 200, response.data)
                shown = next(item for item in self.client.get(f"/api/{publik}/").data if item["id"] == ident)
                self.assertEqual(shown[field], "Nama baru")
                if endpoint == "prestasi":
                    self.assertNotIn("peserta", shown)
                if endpoint == "agenda":
                    self.assertIsNone(shown["tanggal_pelaksanaan"])
                if hidden:
                    self.assertEqual(self.client.patch(detail, hidden, format="json").status_code, 200)
                    self.assertNotIn(ident, [item["id"] for item in self.client.get(f"/api/{publik}/").data])
                self.assertEqual(self.client.delete(detail).status_code, 204)
                self.assertEqual(self.client.get(detail).status_code, 404)

    def test_struktur_menolak_siklus_dan_penghapusan_atasan(self):
        self.login(self.admin)
        url = "/api/kelola/struktur/"
        atasan = self.client.post(url, {"nama": "Atasan"}, format="json").data["id"]
        anak = self.client.post(url, {"nama": "Bawahan", "atasan": atasan}, format="json").data["id"]
        self.assertEqual(self.client.patch(f"{url}{atasan}/", {"atasan": anak}, format="json").status_code, 400)
        self.assertEqual(self.client.delete(f"{url}{atasan}/").status_code, 400)
        self.assertEqual(self.client.get(f"{url}{anak}/").data["atasan"], atasan)

    def test_profil_kontak_spmb_website_dan_penggantian_media(self):
        self.login(self.admin)

        def foto(name):
            buffer = BytesIO()
            Image.new("RGB", (12, 12), "blue").save(buffer, "PNG")
            return SimpleUploadedFile(name, buffer.getvalue(), "image/png")

        with TemporaryDirectory() as storage, override_settings(MEDIA_ROOT=storage):
            for route, fields, public in [
                ("profil", {"nama_singkat": "MIM PK Wirogunan", "sambutan_kepala": "Sambutan uji"}, "/api/profil/"),
                ("kontak", {"whatsapp": "0812 3456 7890"}, "/api/kontak/"),
                ("spmb", {"tahun_spmb": "2029/2030", "tanggal_buka_spmb": None}, "/api/kontak/"),
                ("pengaturan", {"judul_website": "Madrasah", "meta_deskripsi": "Deskripsi website."}, "/api/profil/"),
            ]:
                self.assertEqual(self.client.patch(f"/api/kelola/{route}/", fields, format="json").status_code, 200)
                for key, value in fields.items():
                    self.assertEqual(self.client.get(public).data[key], value)
            self.assertEqual(self.client.patch("/api/kelola/pengaturan/", {"akreditasi": "A"}, format="json").status_code, 400)
            for endpoint, field in (("spmb", "brosur_depan"), ("pengaturan", "logo"), ("profil", "foto_selayang"), ("kontak", "foto_putra")):
                path = f"/api/kelola/{endpoint}/"
                first = self.client.patch(path, {field: foto("awal.png")}, format="multipart")
                second = self.client.patch(path, {field: foto("ganti.png")}, format="multipart")
                self.assertEqual(first.status_code, 200, first.data)
                self.assertEqual(second.status_code, 200, second.data)
                self.assertTrue(second.data[field].endswith("/ganti.png"))
                self.assertNotEqual(first.data[field], second.data[field])
            invalid = self.client.patch("/api/kelola/spmb/", {"brosur_depan": foto("gambar.html")}, format="multipart")
            self.assertEqual(invalid.status_code, 400)
            slide = self.client.post("/api/kelola/hero/", {"gambar": foto("slide.png"), "judul": "Slide baru"}, format="multipart")
            self.assertEqual(slide.status_code, 201, slide.data)
            ident = slide.data["id"]
            self.assertIn(ident, [item["id"] for item in self.client.get("/api/hero/").data])
            self.assertEqual(self.client.patch(f"/api/kelola/hero/{ident}/", {"aktif": False}, format="json").status_code, 200)
            self.assertNotIn(ident, [item["id"] for item in self.client.get("/api/hero/").data])
            self.assertEqual(self.client.delete(f"/api/kelola/hero/{ident}/").status_code, 204)

    def test_foto_personal_dapat_diunggah_diganti_dan_dikosongkan(self):
        self.login(self.admin)
        personel = Pengurus.objects.create(nama="Guru uji", jabatan="Guru", kategori="guru")
        jabatan = JabatanOrganisasi.objects.create(nama="Pengurus uji", nama_tampil="Nama uji")

        def foto(name):
            buffer = BytesIO()
            Image.new("RGB", (12, 12), "blue").save(buffer, "PNG")
            return SimpleUploadedFile(name, buffer.getvalue(), "image/png")

        endpoints = (
            ("/api/kelola/profil/", "/api/profil/", self.profil, "foto_ketua_prm"),
            (f"/api/kelola/guru-karyawan/{personel.pk}/", "/api/pengurus/?direktori=1", personel, "foto"),
            (f"/api/kelola/struktur/{jabatan.pk}/", "/api/struktur/", jabatan, "foto"),
        )
        with TemporaryDirectory() as storage, override_settings(MEDIA_ROOT=storage):
            for editor, public, record, field in endpoints:
                with self.subTest(editor=editor):
                    paths = []
                    for filename in ("awal.png", "ganti.png"):
                        response = self.client.patch(editor, {field: foto(filename)}, format="multipart")
                        self.assertEqual(response.status_code, 200, response.data)
                        result = self.client.get(public).data
                        current = result if field == "foto_ketua_prm" else next(r for r in result if r["id"] == record.pk)
                        self.assertEqual(current[field], response.data[field])
                        self.assertIn("/media/potret-cms/", current[field])
                        self.assertTrue(current[field].endswith("/" + filename))
                        record.refresh_from_db()
                        path = getattr(record, field)
                        self.assertTrue(path.storage.exists(path.name))
                        paths.append((path.storage, path.name))
                    response = self.client.patch(editor, {field: None}, format="json")
                    self.assertEqual(response.status_code, 200, response.data)
                    self.assertIsNone(response.data[field])
                    self.assertTrue(all(storage.exists(name) for storage, name in paths))
                    record.refresh_from_db()
                    self.assertFalse(getattr(record, field))

            # The dashboard submits an empty part when it removes one portrait in a multipart request.
            editor = "/api/kelola/profil/"
            self.assertEqual(self.client.patch(editor, {"foto_ketua_prm": foto("prm.png")}, format="multipart").status_code, 200)
            response = self.client.patch(editor, {"foto_ketua_prm": "", "foto_selayang": foto("gedung.png")}, format="multipart")
            self.assertEqual(response.status_code, 200, response.data)
            self.assertIsNone(response.data["foto_ketua_prm"])
            self.assertTrue(response.data["foto_selayang"].endswith("/gedung.png"))
            call_command("inisialisasi_cms")
            profil = self.client.get("/api/profil/").data
            self.assertIsNone(profil["foto_ketua_prm"])
            self.assertTrue(profil["foto_selayang"].endswith("/gedung.png"))
            self.assertEqual(profil["nama"], self.profil.nama)

    def test_slider_hapus_gambar_bawaan_tanpa_hapus_slide_dan_tetap_dapat_diurutkan(self):
        self.login(self.admin)
        HeroSlide.objects.all().delete()
        lama = HeroSlide.objects.create(file_publik="bawaan.jpg", judul="Judul lama", urutan=2)
        lain = HeroSlide.objects.create(file_publik="lain.jpg", judul="Slide lain", urutan=1)
        path = f"/api/kelola/hero/{lama.pk}/"
        self.assertEqual(self.client.post("/api/kelola/hero/", {"judul": "Tanpa gambar"}, format="json").status_code, 400)
        self.assertEqual(self.client.patch(path, {"gambar": None}, format="json").status_code, 200)
        lama.refresh_from_db()
        self.assertEqual(lama.file_publik, "")
        self.assertEqual(lama.judul, "Judul lama")
        self.assertEqual([row["id"] for row in self.client.get("/api/hero/").data], [lain.pk])

        with TemporaryDirectory() as storage, override_settings(MEDIA_ROOT=storage):
            image = self.client.patch(path, {
                "gambar": foto_uji("slider.png"), "judul": "Judul baru", "subtitle": "Subjudul", "urutan": 0,
            }, format="multipart")
            self.assertEqual(image.status_code, 200, image.data)
            self.assertEqual([row["id"] for row in self.client.get("/api/hero/").data], [lama.pk, lain.pk])
            self.assertEqual(self.client.get(path).data["subtitle"], "Subjudul")
            self.assertEqual(self.client.patch(path, {"aktif": False}, format="json").status_code, 200)
            self.assertEqual([row["id"] for row in self.client.get("/api/hero/").data], [lain.pk])
            self.assertEqual(self.client.delete(path).status_code, 204)

    def test_suntingan_profil_cms_tetap_setelah_inisialisasi_berulang(self):
        # Buat profil lewat alur startup sebelum mengubah nilai bawaannya melalui CMS.
        self.profil.delete()
        with TemporaryDirectory() as storage, override_settings(MEDIA_ROOT=storage):
            call_command("inisialisasi_cms")
            self.login(self.admin)
            perubahan = {
                "tentang": "Narasi yang diperbarui pengurus.",
                "visi": "",
                "nama_ketua_prm": "Ketua PRM uji",
                "tahun_berdiri": None,
                "statistik_2_label": "",
                "statistik_2_nilai": None,
                "statistik_3_nilai": 0,
            }
            response = self.client.patch("/api/kelola/profil/", perubahan, format="json")
            self.assertEqual(response.status_code, 200, response.data)
            gambar = self.client.patch(
                "/api/kelola/profil/", {"gambar_utama": foto_uji("profil-cms.png")}, format="multipart",
            )
            self.assertEqual(gambar.status_code, 200, gambar.data)
            galeri = FotoGaleriFasilitas.objects.get(slug="halaman")
            label = self.client.patch(
                f"/api/kelola/galeri-fasilitas/{galeri.pk}/", {"ilustrasi": False}, format="json",
            )
            self.assertEqual(label.status_code, 200, label.data)
            kepala = Pengurus.objects.get(kepala_madrasah=True)
            komite = JabatanOrganisasi.objects.get(nama="KOMITE")
            prestasi = Prestasi.objects.get(kode_data="kurva-2026")
            for endpoint, fields in (
                (f"guru-karyawan/{kepala.pk}", {"nama": "Kepala uji", "gelar": "Gelar uji"}),
                (f"struktur/{komite.pk}", {"nama_tampil": "Nama komite uji"}),
                (f"prestasi/{prestasi.pk}", {"deskripsi": ""}),
            ):
                edited = self.client.patch(f"/api/kelola/{endpoint}/", fields, format="json")
                self.assertEqual(edited.status_code, 200, edited.data)
            for _ in range(2):
                call_command("inisialisasi_cms")

            self.client.credentials()
            response = self.client.get("/api/profil/")
            self.assertEqual(response.status_code, 200)
            self.assertEqual({field: response.data[field] for field in perubahan}, perubahan)
            self.assertEqual(response.data["gambar_utama"], gambar.data["gambar_utama"])
            galeri.refresh_from_db()
            self.assertFalse(galeri.ilustrasi)
            struktur = {row["nama"]: row for row in self.client.get("/api/struktur/").data}
            self.assertEqual(struktur["KEPALA MADRASAH"]["nama_pengurus"], "Kepala uji, Gelar uji")
            self.assertEqual(struktur["KOMITE"]["nama_pengurus"], "Nama komite uji")
            self.assertEqual(self.client.get(f"/api/prestasi/{prestasi.pk}/").data["deskripsi"], "")
            self.assertEqual(Profil.objects.count(), 1)

    def test_hapus_media_multipart_tetap_menyimpan_file_dan_konten(self):
        self.login(self.admin)
        with TemporaryDirectory() as storage, override_settings(MEDIA_ROOT=storage):
            spmb = "/api/kelola/spmb/"
            contact = "/api/kelola/kontak/"
            self.assertEqual(self.client.patch(contact, {"whatsapp": "+62812-3456-7890"}, format="json").status_code, 200)
            self.assertEqual(self.client.patch(contact, {"whatsapp": "bukan nomor"}, format="json").status_code, 400)
            corrupt = SimpleUploadedFile("rusak.png", b"not an image", content_type="image/png")
            self.assertEqual(self.client.patch(spmb, {"brosur_depan": corrupt}, format="multipart").status_code, 400)
            first = self.client.patch(spmb, {"brosur_depan": foto_uji("brosur.png")}, format="multipart")
            self.assertEqual(first.status_code, 200, first.data)
            self.profil.refresh_from_db()
            old = self.profil.brosur_depan.name
            self.profil.brosur_belakang = old
            self.profil.save(update_fields=["brosur_belakang"])
            response = self.client.patch(spmb, {
                "brosur_depan": "", "whatsapp_spmb_1": "", "status_spmb": "ditutup",
            }, format="multipart")
            self.assertEqual(response.status_code, 200, response.data)
            call_command("inisialisasi_cms")
            publik = self.client.get("/api/kontak/").data
            self.assertIsNone(publik["brosur_depan"])
            self.assertIn("brosur_depan", publik["gambar_disembunyikan"])
            self.assertEqual(publik["whatsapp_spmb_1"], "")
            self.assertEqual(publik["status_spmb"], "ditutup")
            self.assertEqual(self.client.get("/api/kontak/brosur/depan/").status_code, 404)
            download = self.client.get("/api/kontak/brosur/belakang/")
            self.assertEqual(download.status_code, 200)
            with self.profil.brosur_belakang.storage.open(old, "rb") as stored:
                self.assertEqual(b"".join(download.streaming_content), stored.read())
            self.assertTrue(download.closed)

            berita = Berita.objects.create(judul="Berita uji", ringkasan="Ringkasan", isi="Isi uji", gambar_sampul=old)
            detail = f"/api/kelola/berita/{berita.pk}/"
            response = self.client.patch(detail, {"gambar_sampul": ""}, format="multipart")
            self.assertEqual(response.status_code, 200, response.data)
            berita.refresh_from_db()
            self.assertFalse(berita.gambar_sampul)
            self.assertEqual(berita.isi, "Isi uji")
            self.assertTrue(self.profil.brosur_belakang.storage.exists(old))

    def test_hapus_gambar_galeri_dan_prestasi_mengosongkan_aset_bawaan(self):
        self.login(self.admin)
        galeri = FotoGaleriFasilitas.objects.create(slug="galeri-uji", caption="Keterangan", file_publik="lama.png")
        prestasi = Prestasi.objects.create(judul="Prestasi uji", peringkat="Juara", poster_publik="lama.png")
        for endpoint, item, field in (
            ("galeri-fasilitas", galeri, "file_publik"), ("prestasi", prestasi, "poster_publik"),
        ):
            with self.subTest(endpoint=endpoint):
                path = f"/api/kelola/{endpoint}/{item.pk}/"
                response = self.client.patch(path, {"gambar": None}, format="json")
                self.assertEqual(response.status_code, 200, response.data)
                self.assertEqual(response.data[field], "")
                self.assertEqual(self.client.get(path).status_code, 200)

    def test_galeri_menyajikan_sumber_yang_sama_sebelum_dan_sesudah_edit(self):
        self.login(self.admin)

        def baca(label, pk):
            publik = self.client.get("/api/galeri-fasilitas/", HTTP_HOST="localhost")
            panel = self.client.get(f"/api/kelola/galeri-fasilitas/{pk}/")
            self.assertEqual(publik.status_code, 200)
            self.assertEqual(panel.status_code, 200)
            self.assertIn("no-store", publik["Cache-Control"])
            row = next(item for item in publik.data if item["id"] == pk)
            self.assertEqual(row["caption"], label)
            self.assertEqual(row["url_media"], panel.data["url_media"])
            self.assertEqual(row["file_publik"], panel.data["file_publik"])
            return row

        for slug, file in (
            ("halaman", "galeri-halaman.png"),
            ("pembelajaran", "galeri-pembelajaran.png"),
            ("aktivitas", "galeri-aktivitas.png"),
        ):
            bawaan = FotoGaleriFasilitas.objects.get(slug=slug)
            row = baca(bawaan.caption, bawaan.pk)
            self.assertIsNone(row["url_media"])
            self.assertEqual(row["file_publik"], file)

        galeri = FotoGaleriFasilitas.objects.create(
            slug="galeri-uji-sumber", caption="Foto uji", file_publik="galeri-halaman.png",
        )
        path = f"/api/kelola/galeri-fasilitas/{galeri.pk}/"
        before = []
        with TemporaryDirectory() as storage, override_settings(MEDIA_ROOT=storage, MEDIA_URL="/media/"):
            for filename in ("unggahan.png", "pengganti.png"):
                saved = self.client.patch(path, {"gambar": foto_uji(filename)}, format="multipart")
                self.assertEqual(saved.status_code, 200, saved.data)
                row = baca(galeri.caption, galeri.pk)
                self.assertEqual(row["url_media"], f"/media/galeri-fasilitas/{filename}")
                self.assertEqual(row["gambar"], f"http://localhost{row['url_media']}")
                galeri.refresh_from_db()
                before.append(galeri.gambar.name)
                with galeri.gambar.open("rb") as stream:
                    with Image.open(stream) as image:
                        image.verify()

            removed = self.client.patch(path, {"gambar": ""}, format="multipart")
            self.assertEqual(removed.status_code, 200, removed.data)
            call_command("inisialisasi_cms")
            row = baca(galeri.caption, galeri.pk)
            self.assertIsNone(row["gambar"])
            self.assertIsNone(row["url_media"])
            self.assertEqual(row["file_publik"], "")
            self.assertTrue(all(galeri.gambar.storage.exists(name) for name in before))

    def test_foto_kepala_berasal_dari_personel_dan_hak_edit_ditegakkan(self):
        kepala = Pengurus.objects.get(kepala_madrasah=True)
        path = f"/api/kelola/guru-karyawan/{kepala.pk}/"
        self.login(self.staf)
        self.assertEqual(self.client.patch(path, {"foto": None}, format="json").status_code, 403)

        self.login(self.admin)
        with TemporaryDirectory() as storage, override_settings(MEDIA_ROOT=storage):
            result = self.client.patch(path, {
                "foto": foto_uji("kepala.png"), "nama": "Kepala uji", "gelar": "Gelar uji",
            }, format="multipart")
            self.assertEqual(result.status_code, 200, result.data)
            for query in ("", "?direktori=1"):
                publik = next(row for row in self.client.get("/api/pengurus/" + query).data if row["kepala_madrasah"])
                self.assertEqual(publik["nama"], "Kepala uji")
                self.assertEqual(publik["gelar"], "Gelar uji")
                self.assertEqual(publik["foto"], result.data["foto"])
            self.assertEqual(self.client.patch(path, {"foto": None}, format="json").status_code, 200)
            publik = next(row for row in self.client.get("/api/pengurus/?direktori=1").data if row["kepala_madrasah"])
            self.assertIsNone(publik["foto"])
            self.assertEqual(publik["nama"], "Kepala uji")

    def test_api_publik_menyembunyikan_foto_lama_meski_referensinya_masih_tersimpan(self):
        kepala = Pengurus.objects.get(kepala_madrasah=True)
        kepala.foto = "pengurus/pose-lama-uji.jpg"
        kepala.save(update_fields=["foto"])
        self.profil.foto_ketua_prm = "profil/ketua-prm.jpg"
        self.profil.save(update_fields=["foto_ketua_prm"])
        jabatan = JabatanOrganisasi.objects.create(nama="Ketua uji", foto="struktur/ketua.jpg", pengurus=kepala)
        call_command("inisialisasi_cms")

        publik = self.client.get("/api/pengurus/?direktori=1").data
        pemimpin = next(item for item in publik if item["id"] == kepala.pk)
        self.assertIsNone(pemimpin["foto"])
        self.assertEqual(pemimpin["nama"], kepala.nama)
        profil = self.client.get("/api/profil/").data
        self.assertIsNone(profil["foto_ketua_prm"])
        self.assertEqual(profil["nama_ketua_prm"], self.profil.nama_ketua_prm)
        struktur = next(row for row in self.client.get("/api/struktur/").data if row["id"] == jabatan.pk)
        self.assertIsNone(struktur["foto"])

    def test_password_grup_dan_akses_superuser(self):
        self.login(self.admin)
        izin = Permission.objects.get(content_type__app_label="website", codename="view_agenda")
        group = self.client.post("/api/kelola/grup/", {"name": "Pengurus Agenda", "permissions": [izin.pk]}, format="json")
        self.assertEqual(group.status_code, 201, group.data)
        response = self.client.post("/api/kelola/pengguna/", {
            "username": token_urlsafe(8), "password": token_urlsafe(), "groups": [group.data["id"]], "is_superuser": True,
        }, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        self.assertTrue(response.data["is_staff"])
        self.assertFalse(response.data["is_superuser"])
        self.assertNotIn("password", response.data)
        uid = response.data["id"]
        token = self.login(self.staf)
        self.assertEqual(self.client.patch("/api/kelola/akun/", {"is_superuser": True}, format="json").status_code, 200)
        self.staf.refresh_from_db()
        self.assertFalse(self.staf.is_superuser)
        self.assertEqual(self.client.post("/api/kelola/akun/password/", {"password_lama": token_urlsafe(), "password": token_urlsafe()}, format="json").status_code, 400)
        self.assertEqual(self.client.post("/api/kelola/akun/password/", {"password_lama": self.secret, "password": token_urlsafe()}, format="json").status_code, 204)
        self.assertFalse(Token.objects.filter(key=token).exists())
        self.login(self.admin)
        self.assertEqual(self.client.patch(f"/api/kelola/pengguna/{uid}/", {"is_active": False}, format="json").status_code, 200)
        reset = self.client.patch(f"/api/kelola/pengguna/{uid}/", {"password": token_urlsafe()}, format="json")
        self.assertEqual(reset.status_code, 200, reset.data)
        self.assertNotIn("password", reset.data)
        grup = f"/api/kelola/grup/{group.data['id']}/"
        self.assertEqual(self.client.patch(grup, {"name": "Pengurus Agenda Baru"}, format="json").status_code, 200)
        self.assertEqual(self.client.delete(grup).status_code, 204)

    def test_django_admin_tidak_mengizinkan_staf_mengelola_hak_akses(self):
        self.staf.user_permissions.add(*Permission.objects.filter(
            content_type__app_label="auth", codename__in=["view_user", "change_user", "view_group", "change_group"],
        ))
        self.client.force_login(self.staf)
        self.assertEqual(self.client.get("/admin/auth/user/").status_code, 403)
        self.assertEqual(self.client.get("/admin/auth/group/").status_code, 403)
