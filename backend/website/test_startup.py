from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from django.contrib import admin

from django.contrib.auth.models import Group, Permission
from django.core.management import CommandError, call_command
from django.db import OperationalError
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Berita, Fasilitas, Profil


class DockerStartupTest(TestCase):
    def setUp(self):
        self.enterContext(override_settings(MEDIA_ROOT=self.enterContext(TemporaryDirectory())))

    def test_inisialisasi_berulang_mempertahankan_profil_dan_izin(self):
        for _ in range(2):
            call_command("inisialisasi_cms", stdout=StringIO())
        profil = Profil.objects.get(pk=1)
        grup = Group.objects.get(name="Pengurus Madrasah")
        self.assertTrue(grup.permissions.filter(codename="kelola_spmb").exists())

        profil.tagline = "Tagline yang diperbarui pengurus"
        profil.save(update_fields=["tagline"])
        custom_permission = Permission.objects.get(content_type__app_label="website", codename="view_fasilitas")
        grup.permissions.set([custom_permission])

        call_command("inisialisasi_cms", stdout=StringIO())
        profil.refresh_from_db()
        self.assertEqual(profil.tagline, "Tagline yang diperbarui pengurus")
        self.assertEqual(list(grup.permissions.all()), [custom_permission])

    def test_healthcheck_memerlukan_database_yang_tersedia(self):
        url = reverse("health")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertIn("no-store", response["Cache-Control"])
        with patch("config.health.connection.cursor", side_effect=OperationalError("test database unavailable")):
            response = self.client.get(url)
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {"status": "unavailable"})

    def test_katalog_wirogunan_dan_beranda_tetap_setelah_inisialisasi(self):
        semua = ["ruang-kelas", "gedung-putra", "laboratorium-komputer", "masjid", "gedung-putri", "aula-sekolah"]
        gedung = list(Fasilitas.objects.filter(aktif=True, kategori="gedung").values_list("slug", flat=True))
        self.assertEqual(gedung, ["gedung-putra", "gedung-putri"])
        putra = Fasilitas.objects.get(slug="gedung-putra")
        putra.gambar = "fasilitas/foto-gedung-dari-cms.png"
        putra.deskripsi = "Deskripsi yang diperbarui melalui CMS"
        putra.save(update_fields=["gambar", "deskripsi"])

        call_command("inisialisasi_cms", stdout=StringIO())
        katalog = self.client.get("/api/fasilitas/").json()
        beranda = self.client.get("/api/fasilitas/?beranda=1").json()
        self.assertEqual([item["slug"] for item in katalog], semua)
        self.assertEqual([item["slug"] for item in beranda], semua[:3])
        self.assertEqual(katalog[1]["deskripsi"], putra.deskripsi)
        self.assertTrue(beranda[1]["gambar"].endswith("/media/fasilitas/foto-gedung-dari-cms.png"))
        self.assertFalse(Fasilitas.objects.filter(slug__in=["perpustakaan", "ruang-uks"], aktif=True).exists())

    def test_seed_berita_memakai_sampul_yang_tepat_dan_menjaga_suntingan(self):
        call_command("inisialisasi_cms", stdout=StringIO())
        expected = {
            "wawancara-tes-calon-murid-baru-2027-2028": "berita-ppdb.png",
            "asesmen-sumatif-akhir-semester-gasal-2026": "berita-asas.png",
            "milad-muhammadiyah-ke-114": "berita-milad.png",
        }
        self.assertEqual(Berita.objects.count(), 3)
        for slug, cover in expected.items():
            record = Berita.objects.get(slug=slug)
            self.assertEqual(Path(record.gambar_sampul.name).name, cover)
            self.assertTrue(record.gambar_sampul.storage.exists(record.gambar_sampul.name))
        edited = Berita.objects.get(slug="milad-muhammadiyah-ke-114")
        berita_admin = admin.site.get_model_admin(Berita)
        self.assertIn("slug", berita_admin.get_readonly_fields(None, edited))
        self.assertEqual(berita_admin.get_prepopulated_fields(None, edited), {})
        edited.judul = "Judul hasil edit CMS"
        edited.status = "draf"
        edited.save(update_fields=["judul", "status"])
        call_command("seed_berita", stdout=StringIO())
        call_command("inisialisasi_cms", stdout=StringIO())
        edited.refresh_from_db()
        self.assertEqual(edited.judul, "Judul hasil edit CMS")
        self.assertEqual(edited.status, "draf")
        self.assertEqual(Berita.objects.count(), 3)

    def test_inisialisasi_profil_yang_sudah_ada_tidak_menambah_berita(self):
        Profil.objects.create(nama="MIM PK Wirogunan", nama_singkat="MIM PK", jenis="pendidikan")
        call_command("inisialisasi_cms", stdout=StringIO())
        self.assertFalse(Berita.objects.exists())

    @override_settings(PRODUCTION=True)
    def test_seed_historis_ditolak_di_produksi(self):
        with self.assertRaises(CommandError):
            call_command("seed_data", stdout=StringIO())
