
from datetime import date, datetime, timedelta, timezone as datetime_timezone
from io import BytesIO, StringIO
from secrets import token_urlsafe
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.cache import cache
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import override_settings
from django.urls import reverse
from PIL import Image
from django.utils import timezone

from rest_framework.test import APITestCase
from rest_framework.authtoken.models import Token

from .models import Agenda, Profil, Berita, Pesan, Prestasi


class PortalPengurusAPITest(APITestCase):
    def setUp(self):
        cache.clear()
        self.password = token_urlsafe()
        self.staff = get_user_model().objects.create_user(
            username=token_urlsafe(12), password=self.password, first_name="Pengurus", is_staff=True,
        )
        self.staff.user_permissions.add(*Permission.objects.filter(
            content_type__app_label="website", content_type__model__in=["berita", "pesan"],
        ))

    def login(self, user=None, password=None):
        user = user or self.staff
        return self.client.post(
            "/api/auth/token/", {"username": user.get_username(), "password": password or self.password},
            format="json",
        )

    def authorize(self, key):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {key}")

    def test_sesi_staf_login_verifikasi_dan_cabut_token(self):
        self.assertEqual(self.client.get("/api/kelola/ringkasan/").status_code, 401)
        self.assertEqual(self.login(password=token_urlsafe()).status_code, 400)
        response = self.login()
        self.assertEqual(response.status_code, 200)
        token = response.data["token"]
        self.authorize(token)
        sesi = self.client.get("/api/auth/me/")
        self.assertEqual(sesi.data["username"], self.staff.username)
        self.assertEqual(sesi.data["nama"], "Pengurus")
        self.assertFalse(sesi.data["is_superuser"])
        self.assertIn("website.view_berita", sesi.data["izin"])
        self.assertIn("no-store", sesi["Cache-Control"])
        self.assertEqual(self.client.post("/api/auth/logout/").status_code, 204)
        self.assertFalse(Token.objects.filter(key=token).exists())
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)

    def test_nonstaf_dan_staf_nonaktif_ditolak(self):
        nonstaf = get_user_model().objects.create_user(username=token_urlsafe(12), password=self.password)
        self.assertEqual(self.login(user=nonstaf).status_code, 403)
        self.authorize(Token.objects.create(user=nonstaf).key)
        for endpoint in ("auth/me/", "kelola/ringkasan/", "kelola/berita/", "kelola/pesan/"):
            self.assertEqual(self.client.get(f"/api/{endpoint}").status_code, 403)

        inactive_token = Token.objects.create(user=self.staff)
        self.staff.is_active = False
        self.staff.save(update_fields=["is_active"])
        self.client.credentials()
        self.assertEqual(self.login().status_code, 400)
        self.authorize(inactive_token.key)
        self.assertEqual(self.client.get("/api/kelola/ringkasan/").status_code, 401)

    def test_batas_login_dan_formulir_kontak(self):
        for _ in range(10):
            self.assertEqual(self.login(password="salah").status_code, 400)
        self.assertEqual(self.login().status_code, 429)

        pesan = {
            "nama": "Pengunjung", "email": "audit@example.org", "subjek": "Uji formulir",
            "pesan": "Mohon informasi terbaru tentang madrasah.",
        }
        for _ in range(5):
            self.assertEqual(self.client.post("/api/pesan/", pesan, format="json").status_code, 201)
        self.assertEqual(self.client.post("/api/pesan/", pesan, format="json").status_code, 429)
        self.assertEqual(Pesan.objects.count(), 5)

    def test_crud_berita_dengan_sampul_draf_publikasi_dan_paginasi(self):
        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            self.authorize(self.login().data["token"])
            image = BytesIO()
            Image.new("RGB", (8, 8), "blue").save(image, format="PNG")
            berita = {"judul": "Liputan Madrasah", "ringkasan": "Ringkasan liputan", "isi": "Isi berita madrasah.", "status": "draf"}
            response = self.client.post(
                "/api/kelola/berita/",
                {**berita, "gambar_sampul": SimpleUploadedFile("uji.png", image.getvalue(), "image/png")},
                format="multipart",
            )
            self.assertEqual(response.status_code, 201)
            item = response.data
            self.assertTrue(item["gambar_sampul"].endswith("/berita/uji.png"))
            self.assertEqual(self.client.get(f"/api/berita/{item['slug']}/").status_code, 404)
            duplikat = self.client.post("/api/kelola/berita/", berita, format="json").data
            self.assertNotEqual(item["slug"], duplikat["slug"])
            Berita.objects.bulk_create([
                Berita(judul=f"Berita {n}", slug=f"berita-{n}", ringkasan="Ringkasan", isi="Isi")
                for n in range(10)
            ])
            page = self.client.get("/api/kelola/berita/", {"status": "draf", "page": 2}).data
            self.assertEqual(page["count"], 12)
            self.assertEqual(len(page["results"]), 2)
            self.assertEqual(self.client.get("/api/kelola/berita/", {"search": "Liputan"}).data["count"], 2)
            endpoint = f"/api/kelola/berita/{item['id']}/"
            edited = self.client.patch(endpoint, {"judul": "Liputan Diperbarui", "status": "terbit"}, format="multipart")
            self.assertEqual(edited.status_code, 200)
            self.assertEqual(edited.data["slug"], item["slug"])
            self.assertEqual(edited.data["gambar_sampul"], item["gambar_sampul"])
            self.client.credentials()
            self.assertEqual(self.client.get(f"/api/berita/{item['slug']}/").data["judul"], "Liputan Diperbarui")
            self.authorize(Token.objects.get(user=self.staff).key)
            self.assertEqual(self.client.get("/api/kelola/ringkasan/").data["berita_terbit"], 1)
            self.assertEqual(self.client.delete(endpoint).status_code, 204)
            self.assertEqual(self.client.get(endpoint).status_code, 404)

    def test_pesan_kontak_masuk_ke_ringkasan_dan_dapat_ditandai(self):
        response = self.client.post("/api/pesan/", {
            "nama": "Pengunjung", "email": "pengunjung@example.org", "subjek": "Pendaftaran",
            "pesan": "Mohon informasi pendaftaran murid baru.",
        }, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(self.client.get("/api/pesan/").status_code, 405)
        self.assertEqual(self.client.get("/api/kelola/pesan/").status_code, 401)
        self.authorize(self.login().data["token"])
        data = self.client.get("/api/kelola/pesan/", {"status": "baru", "search": "Pendaftaran"}).data
        self.assertEqual(data["count"], 1)
        item = data["results"][0]
        endpoint = f"/api/kelola/pesan/{item['id']}/"
        self.assertEqual(self.client.get(endpoint).data["email"], "pengunjung@example.org")
        self.assertEqual(self.client.get("/api/kelola/ringkasan/").data["pesan_baru"], 1)
        self.assertTrue(self.client.patch(endpoint, {"sudah_dibaca": True}, format="json").data["sudah_dibaca"])
        self.assertEqual(self.client.get("/api/kelola/pesan/", {"status": "baru"}).data["count"], 0)
        self.assertEqual(self.client.get("/api/kelola/pesan/", {"status": "dibaca"}).data["count"], 1)
        self.assertEqual(self.client.get("/api/kelola/ringkasan/").data["pesan_baru"], 0)

    def test_total_pesan_baru_independen_dari_halaman_filter_dan_pencarian(self):
        pesan = {"nama": "Pengunjung", "email": "pengunjung@example.org", "pesan": "Mohon informasi madrasah."}
        Pesan.objects.bulk_create(
            [Pesan(**pesan, subjek=f"Pesan baru {index}") for index in range(13)]
            + [Pesan(**pesan, subjek="Arsip", sudah_dibaca=True)]
        )
        self.authorize(self.login().data["token"])
        ringkasan = "/api/kelola/ringkasan/"
        daftar = "/api/kelola/pesan/"

        page = self.client.get(daftar, {"status": "baru", "page": 2}).data
        self.assertEqual(page["count"], 13)
        self.assertEqual(len(page["results"]), 3)
        self.assertTrue(all(item["sudah_dibaca"] is False for item in page["results"]))
        self.assertEqual(self.client.get(daftar, {"status": "dibaca", "search": "Arsip"}).data["count"], 1)
        self.assertEqual(self.client.get(daftar, {"search": "tidak-cocok"}).data["count"], 0)
        summary = self.client.get(ringkasan, {"status": "dibaca", "search": "tidak-cocok", "page": 2})
        self.assertIn("no-store", summary["Cache-Control"])
        self.assertEqual(len(summary.data["pesan_terbaru"]), 4)
        self.assertEqual(summary.data["pesan_baru"], 13)

        response = self.client.post("/api/pesan/", {**pesan, "subjek": "Pesan masuk baru"}, format="json")
        self.assertEqual(response.status_code, 201)
        summary = self.client.get(ringkasan).data
        self.assertEqual(summary["pesan_baru"], 14)
        terbaru = summary["pesan_terbaru"][0]
        self.assertFalse(terbaru["sudah_dibaca"])

        detail = f"{daftar}{terbaru['id']}/"
        response = self.client.patch(detail, {"sudah_dibaca": True}, format="json")
        self.assertTrue(response.data["sudah_dibaca"])
        self.assertTrue(self.client.get(detail).data["sudah_dibaca"])
        self.assertEqual(self.client.get(ringkasan).data["pesan_baru"], 13)

        # Simulate deletion in the database without changing dashboard delete permissions.
        Pesan.objects.filter(pk=terbaru["id"]).delete()
        self.assertEqual(self.client.get(ringkasan).data["pesan_baru"], 13)
        Pesan.objects.filter(pk=page["results"][0]["id"]).delete()
        self.assertEqual(self.client.get(ringkasan).data["pesan_baru"], 12)


class KontakAPITest(APITestCase):
    def test_kontak_memuat_pengaturan_admin_dan_mengunduh_sisi_asli(self):
        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            profil = Profil(
                email="kontak@example.org", jam_layanan="Senin, 08.00–12.00 WIB",
                tahun_spmb="2028/2029", petugas_spmb_1="Petugas Baru",
                whatsapp_spmb_1="0812 3456 7890", instagram="https://www.instagram.com/akunbaru/",
            )
            for sisi in ("depan", "belakang"):
                getattr(profil, f"brosur_{sisi}").save(
                    f"asli-{sisi}.jpg", ContentFile(sisi.encode()), save=False,
                )
            profil.save()

            response = self.client.get(reverse("kontak"))
            self.assertEqual(response.status_code, 200)
            for field in ("email", "jam_layanan", "tahun_spmb", "petugas_spmb_1", "whatsapp_spmb_1", "instagram"):
                self.assertEqual(response.data[field], getattr(profil, field))
            for sisi in ("depan", "belakang"):
                self.assertTrue(response.data[f"brosur_{sisi}"].endswith(f"/spmb/asli-{sisi}.jpg"))
                unduhan = self.client.get(reverse("unduh-brosur", args=[sisi]))
                self.assertEqual(unduhan.status_code, 200)
                self.assertEqual(unduhan["Content-Disposition"], f'attachment; filename="asli-{sisi}.jpg"')
                # Exhausting the test client's iterator closes the response inside its signal guard.
                self.assertEqual(b"".join(unduhan.streaming_content), sisi.encode())
                self.assertTrue(unduhan.closed)
            self.assertTrue(Profil.objects.filter(pk=profil.pk).exists())

    def test_kontak_tetap_tersedia_sebelum_profil_atau_brosur_diisi(self):
        response = self.client.get(reverse("kontak"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["tahun_spmb"], "2027/2028")
        self.assertIsNone(response.data["brosur_depan"])
        self.assertEqual(self.client.get(reverse("unduh-brosur", args=["depan"])).status_code, 404)


class PrestasiAPITest(APITestCase):
    def test_seed_arsipkan_data_lama_dan_pertahankan_suntingan_admin(self):
        lama = Prestasi.objects.create(
            judul="Prestasi lama",
            peringkat="Juara 1",
            sumber="https://sditmuhalkautsar.sch.id/prestasi-siswa/",
        )

        call_command("seed_prestasi", stdout=StringIO())
        lama.refresh_from_db()
        self.assertTrue(lama.diarsipkan)
        self.assertEqual(self.client.get(f"/api/prestasi/{lama.pk}/").status_code, 404)

        kurva = Prestasi.objects.get(kode_data="kurva-2026")
        kurva.judul = "Olimpiade KURVA Bidang Sains (suntingan admin)"
        kurva.save(update_fields=["judul"])
        call_command("seed_prestasi", stdout=StringIO())
        kurva.refresh_from_db()
        self.assertIn("suntingan admin", kurva.judul)
        self.assertEqual(Prestasi.objects.filter(diarsipkan=False).count(), 7)

    def test_prestasi_publik_diurutkan_dan_detail_menampilkan_poster(self):
        response = self.client.get("/api/prestasi/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([item["poster_publik"] for item in response.data], [
            "prestasi-kurva.png", "prestasi-obor-langit.png", "prestasi-kmsi.png",
            "prestasi-olimpiade-pelajar.png", "prestasi-osmjt.png",
            "prestasi-tapak-suci.png", "prestasi-massa.png",
        ])
        self.assertEqual(response.data[0]["jenis_tanggal_label"], "Publikasi")
        self.assertEqual(response.data[3]["tingkat"], "")
        self.assertIn("Fathan Almaisan Zhafar", response.data[6]["deskripsi"])

        tapak_suci = response.data[5]
        detail = self.client.get(f"/api/prestasi/{tapak_suci['id']}/")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.data["tanggal"], "2025-12-22")
        self.assertEqual(detail.data["tanggal_selesai"], "2025-12-23")
        self.assertEqual(detail.data["kategori_label"], "Nonakademik")

        Prestasi.objects.filter(pk=tapak_suci["id"]).update(gambar="prestasi/unggahan.png")
        detail = self.client.get(f"/api/prestasi/{tapak_suci['id']}/")
        self.assertTrue(detail.data["gambar"].endswith("/media/prestasi/unggahan.png"))
        self.assertEqual(detail.data["poster_publik"], "prestasi-tapak-suci.png")


class AgendaAPITest(APITestCase):
    def test_agenda_wirogunan_mempertahankan_jadwal_asli(self):
        response = self.client.get("/api/agenda/")
        self.assertEqual(response.status_code, 200)
        agenda = {item["nama_kegiatan"]: item for item in response.data}
        self.assertEqual(len(response.data), 7)
        self.assertEqual(set(agenda), {
            "Market Day", "SPMB Tahun Ajaran 2027/2028", "Pesantren Kilat Ramadan",
            "ASAT (Asesmen Sumatif Akhir Tahun)", "ASAS (Asesmen Sumatif Akhir Semester)",
            "Qur'an Camp", "Wisuda Tahfidz Al-Qur'an Juz 29 dan 30",
        })

        market_day = agenda["Market Day"]
        self.assertEqual(market_day["tanggal_pelaksanaan"], "2027-01-28")
        self.assertEqual(market_day["status"], "terjadwal")
        self.assertEqual(market_day["kategori"], "kegiatan_siswa")
        self.assertIsNone(market_day["waktu_mulai"])
        self.assertEqual(market_day["tempat"], "")

        spmb = agenda["SPMB Tahun Ajaran 2027/2028"]
        self.assertEqual(spmb["status"], "berlangsung")
        self.assertIn("Hingga akhir November 2026, tercatat 49 siswa", spmb["keterangan"])
        self.assertIsNone(spmb["tanggal_pelaksanaan"])

        for nama, periode in [
            ("Pesantren Kilat Ramadan", "Ramadan"),
            ("ASAT (Asesmen Sumatif Akhir Tahun)", "Akhir Mei"),
            ("ASAS (Asesmen Sumatif Akhir Semester)", "Desember"),
            ("Qur'an Camp", "Tanggal belum ditentukan"),
            ("Wisuda Tahfidz Al-Qur'an Juz 29 dan 30", "Semester 1"),
        ]:
            with self.subTest(agenda=nama):
                self.assertEqual(agenda[nama]["status"], "tentatif")
                self.assertEqual(agenda[nama]["periode"], periode)
                self.assertIsNone(agenda[nama]["tanggal_pelaksanaan"])
                self.assertIsNone(agenda[nama]["waktu_mulai"])

        self.assertIn(
            "Pada tahun 2026, wisuda tahfidz diikuti 74 peserta",
            agenda["Wisuda Tahfidz Al-Qur'an Juz 29 dan 30"]["keterangan"],
        )

    def test_agenda_beranda_dan_filter_waktu(self):
        waktu_publik = datetime(2027, 1, 28, 14, tzinfo=datetime_timezone.utc)
        lama = Agenda.objects.create(
            nama_kegiatan="Agenda pengujian sebelumnya", tanggal=date(2027, 1, 27)
        )
        with patch("website.views.timezone.now", return_value=waktu_publik):
            response = self.client.get("/api/agenda/", {"waktu": "beranda"})
            self.assertEqual(response.status_code, 200)
            self.assertEqual([agenda["nama_kegiatan"] for agenda in response.data], [
                "SPMB Tahun Ajaran 2027/2028", "Market Day", "Pesantren Kilat Ramadan",
            ])

            response = self.client.get("/api/agenda/", {"waktu": "akan-datang"})
            self.assertEqual([agenda["nama_kegiatan"] for agenda in response.data], ["Market Day"])
            response = self.client.get("/api/agenda/", {"waktu": "selesai"})
            self.assertEqual([agenda["id"] for agenda in response.data], [lama.pk])

        with patch(
            "website.views.timezone.now", return_value=waktu_publik + timedelta(days=1)
        ):
            response = self.client.get("/api/agenda/", {"waktu": "beranda"})
            self.assertEqual([agenda["nama_kegiatan"] for agenda in response.data], [
                "SPMB Tahun Ajaran 2027/2028", "Pesantren Kilat Ramadan",
            ])

    def test_agenda_diarsipkan_tidak_tampil_ke_publik(self):
        arsip = Agenda.objects.create(
            nama_kegiatan="Arsip pengujian", tanggal=date(2027, 1, 27), diarsipkan=True
        )
        response = self.client.get("/api/agenda/")
        self.assertNotIn(arsip.id, [agenda["id"] for agenda in response.data])
        self.assertEqual(self.client.get(f"/api/agenda/{arsip.pk}/").status_code, 404)
        self.assertTrue(Agenda.objects.filter(pk=arsip.pk, diarsipkan=True).exists())

    def test_waktu_mulai_lama_mempertahankan_tanggal_wib(self):
        berwaktu = Agenda.objects.create(
            nama_kegiatan="Agenda pengujian dengan jam",
            waktu_mulai=datetime(2027, 1, 28, 18, 30, tzinfo=datetime_timezone.utc),
            tempat="Lokasi pengujian",
        )
        response = self.client.get(f"/api/agenda/{berwaktu.pk}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["tanggal_pelaksanaan"], "2027-01-29")
        self.assertTrue(response.data["waktu_mulai"].startswith("2027-01-29T01:30:00"))
        self.assertEqual(response.data["tempat"], "Lokasi pengujian")


class WebsiteAPITest(APITestCase):

    def setUp(self):
        cache.clear()

        Profil.objects.create(
            nama="SDIT Muhammadiyah Al-Kautsar",
            nama_singkat="SDIT Al-Kautsar",
            jenis="pendidikan"
        )

        self.berita = Berita.objects.create(
            judul="Berita Pengujian",
            ringkasan="Ringkasan pengujian",
            isi="Isi berita untuk pengujian API.",
            status="terbit"
        )

        self.draf = Berita.objects.create(
            judul="Berita Draf",
            ringkasan="Ringkasan draf",
            isi="Isi berita draf",
            status="draf"
        )

        self.berita_masa_depan = Berita.objects.create(
            judul="Berita Masa Depan",
            ringkasan="Ringkasan",
            isi="Isi berita",
            status="terbit",
            tanggal_terbit=timezone.now() + timedelta(days=1)
        )

        User = get_user_model()

        self.staff = User.objects.create_user(
            username="staff_test",
            password="TestPassword2026!",
            is_staff=True
        )
        self.staff.user_permissions.add(*Permission.objects.filter(
            content_type__app_label="website", content_type__model__in=["berita", "pesan"],
        ))

        self.nonstaff = User.objects.create_user(
            username="user_test",
            password="TestPassword2026!",
            is_staff=False
        )

        self.staff_token = Token.objects.create(
            user=self.staff
        )

        self.nonstaff_token = Token.objects.create(
            user=self.nonstaff
        )

    # TEST 1: Semua endpoint publik
    def test_endpoint_publik(self):
        urls = [
            "/api/profil/",
            "/api/pengurus/",
            "/api/layanan/",
            "/api/berita/",
            "/api/agenda/?waktu=akan-datang",
            "/api/agenda/?waktu=selesai",
            "/api/tautan/",
        ]

        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)

    # TEST 2: Berita draf dan masa depan tersembunyi
    def test_berita_tidak_terbit(self):
        response = self.client.get("/api/berita/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

        for berita in [self.draf, self.berita_masa_depan]:
            response = self.client.get(
                f"/api/berita/{berita.slug}/"
            )
            self.assertEqual(response.status_code, 404)

    def test_berita_diurutkan_dan_dipaginasi(self):
        berita_terlama = Berita.objects.create(
            judul="Berita Lebih Lama",
            ringkasan="Ringkasan berita",
            isi="Isi berita",
            tanggal_terbit=self.berita.tanggal_terbit - timedelta(days=1),
            status="terbit",
        )
        berita_baru = [
            Berita.objects.create(
                judul=f"Berita Terbit {index}",
                ringkasan="Ringkasan berita",
                isi="Isi berita",
                tanggal_terbit=self.berita.tanggal_terbit,
                status="terbit",
            )
            for index in range(5)
        ]

        response = self.client.get("/api/berita/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 7)
        self.assertEqual(
            [item["slug"] for item in response.data["results"]],
            [item.slug for item in reversed(berita_baru)] + [self.berita.slug],
        )
        self.assertIsNone(response.data["previous"])
        self.assertIsNotNone(response.data["next"])

        response = self.client.get("/api/berita/", {"page": 2})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [item["slug"] for item in response.data["results"]],
            [berita_terlama.slug],
        )
        self.assertIsNotNone(response.data["previous"])
        self.assertIsNone(response.data["next"])

    def test_berita_dicari_berdasarkan_judul_dan_isi(self):
        for search, expected in [
            ("Berita Pengujian", [self.berita.slug]),
            ("untuk pengujian API", [self.berita.slug]),
            ("draf", []),
            ("Masa Depan", []),
        ]:
            with self.subTest(search=search):
                response = self.client.get("/api/berita/", {"search": search})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    [item["slug"] for item in response.data["results"]],
                    expected,
                )

        response = self.client.get(f"/api/berita/{self.berita.slug}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["isi"], self.berita.isi)
        self.assertEqual(self.client.get("/api/berita/tidak-ada/").status_code, 404)

    # TEST 3: Pesan valid
    def test_pesan_valid(self):
        data = {
            "nama": "Pengunjung Test",
            "email": "test@example.com",
            "subjek": "Informasi Sekolah",
            "pesan": "Saya ingin mengetahui informasi program sekolah."
        }

        response = self.client.post(
            "/api/pesan/", data, format="json"
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Pesan.objects.count(), 1)

    # TEST 4: Pesan tidak valid
    def test_pesan_tidak_valid(self):
        data = {
            "nama": "Pengunjung Test",
            "email": "email-salah",
            "subjek": "Test",
            "pesan": "Halo"
        }

        response = self.client.post(
            "/api/pesan/", data, format="json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Pesan.objects.count(), 0)

    def test_pesan_hanya_bisa_dibaca_staf_dan_status_bisa_diubah_di_admin(self):
        pesan = Pesan.objects.create(
            nama="Pengunjung Test",
            email="test@example.com",
            subjek="Informasi Sekolah",
            pesan="Saya ingin mengetahui informasi program sekolah.",
        )
        self.assertEqual(self.client.get("/api/pesan/").status_code, 405)
        self.assertEqual(self.client.get(f"/api/pesan/{pesan.pk}/").status_code, 404)
        self.assertEqual(self.client.get("/api/kelola/pesan/").status_code, 401)

        self.staff.user_permissions.add(Permission.objects.get(
            content_type__app_label="website", codename="change_pesan",
        ))
        self.client.force_login(self.staff)
        url = f"/admin/website/pesan/{pesan.pk}/change/"
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(
            self.client.post(url, {"sudah_dibaca": "on", "_save": "Simpan"}).status_code,
            302,
        )
        pesan.refresh_from_db()
        self.assertTrue(pesan.sudah_dibaca)

    # TEST 5: Akses kelola tanpa token
    def test_kelola_tanpa_token(self):
        response = self.client.get(
            "/api/kelola/berita/"
        )

        self.assertEqual(response.status_code, 401)

    # TEST 6: Staff dapat membuat berita
    def test_staff_membuat_berita(self):
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.staff_token.key}"
        )

        data = {
            "judul": "Berita Baru Test",
            "ringkasan": "Ringkasan berita baru",
            "isi": "Isi berita baru untuk pengujian.",
            "status": "terbit"
        }

        response = self.client.post(
            "/api/kelola/berita/",
            data,
            format="json"
        )

        self.assertEqual(response.status_code, 201)

        self.assertTrue(
            Berita.objects.filter(
                judul="Berita Baru Test"
            ).exists()
        )

    # TEST 7: Nonstaff ditolak
    def test_nonstaff_ditolak(self):
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.nonstaff_token.key}"
        )

        response = self.client.get(
            "/api/kelola/berita/"
        )

        self.assertEqual(response.status_code, 403)

    # TEST 8: Slug otomatis dan unik
    def test_slug_unik(self):
        berita_baru = Berita.objects.create(
            judul=self.berita.judul,
            ringkasan="Ringkasan",
            isi="Isi berita",
            status="terbit"
        )

        self.assertTrue(berita_baru.slug)

        self.assertNotEqual(
            self.berita.slug,
            berita_baru.slug
        )

    # TEST 9: Login staff
    def test_login_staff(self):
        response = self.client.post(
            "/api/auth/token/",
            {
                "username": "staff_test",
                "password": "TestPassword2026!"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("token", response.data)
