from importlib import import_module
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
from PIL import Image

from .models import Berita, Fasilitas, JabatanOrganisasi, Layanan, Pengurus, Profil
from .seed_assets import direktori_aset_awal


class DockerStartupTest(TestCase):
    def setUp(self):
        self.enterContext(override_settings(MEDIA_ROOT=self.enterContext(TemporaryDirectory())))

    def test_profil_baru_dan_statistik_tersedia_di_api_publik(self):
        self.assertFalse(Profil.objects.exists())
        call_command("inisialisasi_cms", stdout=StringIO())

        response = self.client.get(reverse("profil"))
        self.assertEqual(response.status_code, 200)
        profil = response.json()
        self.assertEqual(profil["nama_singkat"], "MIM PK Wirogunan")
        self.assertEqual(profil["tahun_berdiri"], 2015)
        for nomor, (label, nilai) in enumerate((
            ("Tahun Berdiri", 2015),
            ("Siswa", 294),
            ("Pendidik", 23),
            ("Tenaga Kependidikan", 2),
        ), start=1):
            with self.subTest(statistik=nomor):
                self.assertEqual(profil[f"statistik_{nomor}_label"], label)
                self.assertEqual(profil[f"statistik_{nomor}_nilai"], nilai)
        self.assertEqual(profil["tentang"], "")
        self.assertIn("Berawal dari tanah wakaf dan dua ruang kelas", profil["selayang_deskripsi"])
        self.assertIn("Berawal dari tanah yang diwakafkan dan dua ruang kelas", profil["sejarah"])
        self.assertEqual(profil["visi"], "Terwujudnya generasi idaman yaitu\nIslami, cerdas, mandiri.")
        self.assertEqual(len(profil["misi"].splitlines()), 4)
        self.assertEqual(profil["nama_ketua_prm"], "Dr. H. Dzanurusyamsi, M.H.")
        self.assertTrue(profil["sambutan_kepala"].endswith("Wassalamu’alaikum wr. wb."))
        self.assertTrue(profil["sambutan_prm"].endswith("ridho Allah SWT. Aamiin."))
        self.assertIsNone(profil["foto_ketua_prm"])

    def test_konten_dan_gambar_awal_tersedia_di_endpoint_publik(self):
        personel_ids = set(Pengurus.objects.filter(aktif=True).values_list("id", flat=True))
        relasi_struktur = list(
            JabatanOrganisasi.objects.order_by("id").values_list("id", "atasan_id", "pengurus_id")
        )
        call_command("inisialisasi_cms", stdout=StringIO())
        data = {}
        for route in (
            "profil", "hero", "struktur", "pengurus", "layanan", "fasilitas",
            "galeri-fasilitas", "berita", "prestasi", "agenda", "kontak", "tautan",
        ):
            with self.subTest(route=route):
                query = "?direktori=1" if route == "pengurus" else ""
                response = self.client.get(f"/api/{route}/{query}")
                self.assertEqual(response.status_code, 200)
                data[route] = response.json()
                self.assertTrue(data[route])

        self.assertEqual([row["file_publik"] for row in data["hero"]],
                         ["hero-wirogunan-hd-2.jpg", "hero-wirogunan-hd-1.jpg"])
        personel_resmi = import_module("website.migrations.0013_data_personel_wirogunan").PERSONEL
        direktori = sorted(data["pengurus"], key=lambda row: row["urutan"])
        self.assertEqual(len(direktori), 22)
        self.assertEqual({row["id"] for row in direktori}, personel_ids)
        self.assertEqual(
            [(row["nama"], row["jabatan"], row["kategori"], row["pimpinan"]) for row in direktori],
            list(personel_resmi),
        )
        self.assertTrue(all(row["gelar"] == "" for row in direktori))
        pimpinan = next(row for row in data["pengurus"] if row["kepala_madrasah"])
        self.assertEqual((pimpinan["nama"], pimpinan["gelar"], pimpinan["foto"]),
                         ("M. Ibnu Haris, S.Pd.", "", None))
        self.assertEqual(
            list(JabatanOrganisasi.objects.order_by("id").values_list("id", "atasan_id", "pengurus_id")),
            relasi_struktur,
        )
        struktur = {row["nama"]: row for row in data["struktur"]}
        self.assertEqual(struktur["KEPALA MADRASAH"]["nama_pengurus"], pimpinan["nama"])
        self.assertEqual(struktur["KOMITE"]["nama_pengurus"], "Ria Nur Utami")
        self.assertEqual(struktur["KOMITE"]["atasan"], struktur["KEPALA MADRASAH"]["id"])
        self.assertEqual({row["slug"]: row["ilustrasi"] for row in data["galeri-fasilitas"]},
                         {"halaman": True, "pembelajaran": False, "aktivitas": True})
        prestasi_resmi = import_module("website.migrations.0009_seed_prestasi_wirogunan").DATA_PRESTASI
        self.assertEqual(len(data["prestasi"]), 7)
        self.assertEqual(
            {row["poster_publik"]: row["deskripsi"] for row in data["prestasi"]},
            {row["poster_publik"]: row["deskripsi"] for _, row in prestasi_resmi},
        )

        aset_publik = Path(__file__).resolve().parents[2] / "frontend" / "public"
        if aset_publik.is_dir():
            for records, field in ((data["hero"], "file_publik"), (data["galeri-fasilitas"], "file_publik"),
                                   (data["prestasi"], "poster_publik")):
                for record in records:
                    with Image.open(aset_publik / record[field]) as gambar:
                        gambar.verify()

        profil = Profil.objects.get()
        for field, filename in (
            (profil.gambar_utama, "hero-wirogunan-hd-2.jpg"),
            (profil.foto_selayang, "selayang-wirogunan-hd.png"),
            (profil.brosur_depan, "brosur-spmb-depan.jpg"),
            (profil.brosur_belakang, "brosur-spmb-belakang.jpg"),
            (Layanan.objects.get(slug="tahfidz-al-quran").gambar, "tahfidz2.png"),
            (Layanan.objects.get(slug="quran-camp").gambar, "program-quran-camp.png"),
        ):
            with field.open("rb") as berkas:
                self.assertEqual(berkas.read(), (direktori_aset_awal() / filename).read_bytes())
        for sisi in ("depan", "belakang"):
            response = self.client.get(f"/api/kontak/brosur/{sisi}/")
            self.assertEqual(response.status_code, 200)
            # Habiskan stream agar test client menutup respons melalui wrapper sinyalnya.
            self.assertEqual(
                b"".join(response.streaming_content),
                (direktori_aset_awal() / f"brosur-spmb-{sisi}.jpg").read_bytes(),
            )
            self.assertTrue(response.closed)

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
