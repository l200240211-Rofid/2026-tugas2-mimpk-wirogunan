from django.contrib.auth.models import Group, Permission
from django.core.files import File
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from website.data_awal_wirogunan import PROFIL_PUBLIK
from website.models import HeroSlide, Layanan, Profil
from website.seed_assets import direktori_aset_awal


def simpan_gambar_awal(record, **gambar):
    aset = direktori_aset_awal()
    for kolom, nama in gambar.items():
        sumber = aset / nama
        if not sumber.is_file():
            raise CommandError(f"Aset awal tidak ditemukan: {nama}")
        field = getattr(record, kolom)
        tujuan = f"seed-awal/{nama}"
        # Gunakan kembali aset bawaan apabila startup sebelumnya terhenti setelah menyalinnya.
        if not field.storage.exists(tujuan):
            with sumber.open("rb") as berkas:
                tujuan = field.storage.save(tujuan, File(berkas))
        field.name = tujuan
    record.save(update_fields=gambar.keys())


def lengkapi_data_awal(profil):
    simpan_gambar_awal(
        profil,
        gambar_utama="hero-wirogunan-hd-2.jpg",
        foto_selayang="selayang-wirogunan-hd.png",
        brosur_depan="brosur-spmb-depan.jpg",
        brosur_belakang="brosur-spmb-belakang.jpg",
    )
    for urutan, gambar in ((1, 2), (2, 1)):
        HeroSlide.objects.filter(
            urutan=urutan, file_publik=f"hero-wirogunan-hd-{urutan}.jpg", gambar="",
        ).update(file_publik=f"hero-wirogunan-hd-{gambar}.jpg")

    # Personel, struktur, galeri, dan prestasi mempertahankan data dari migrasi.
    for slug, nama in (("tahfidz-al-quran", "tahfidz2.png"), ("quran-camp", "program-quran-camp.png")):
        program = Layanan.objects.filter(slug=slug, gambar="").first()
        if program:
            simpan_gambar_awal(program, gambar=nama)


class Command(BaseCommand):
    help = "Siapkan profil awal dan grup pengurus tanpa menimpa pengaturan yang sudah ada."

    @transaction.atomic
    def handle(self, *args, **options):
        profil, profil_baru = Profil.objects.get_or_create(pk=1, defaults={
            "nama": "MI Muhammadiyah Program Khusus Wirogunan",
            "nama_singkat": "MIM PK Wirogunan",
            "jenis": "pendidikan",
            "tagline": "Islami, Cerdas, dan Mandiri",
            "organisasi_induk": "PRM Wirogunan",
            "tahun_berdiri": 2015,
            "statistik_1_label": "Tahun Berdiri",
            "statistik_1_nilai": 2015,
            "statistik_2_label": "Siswa",
            "statistik_2_nilai": 294,
            "statistik_3_label": "Pendidik",
            "statistik_3_nilai": 23,
            "statistik_4_label": "Tenaga Kependidikan",
            "statistik_4_nilai": 2,
            "tentang": "",
            # Salinan narasi Wirogunan dari migrasi 0020 untuk database tanpa Profil.
            "sejarah": (
                "MI Muhammadiyah Program Khusus Wirogunan (MIM PK Wirogunan) didirikan pada tahun 2015 "
                "atas inisiatif Pimpinan Ranting Muhammadiyah melalui musyawarah untuk mendirikan lembaga "
                "pendidikan bagi masyarakat Wirogunan.\n\n"
                "Pendirian madrasah dilatarbelakangi oleh kebutuhan masyarakat terhadap pendidikan yang "
                "tidak hanya mengutamakan ilmu pengetahuan, tetapi juga pendidikan agama Islam.\n\n"
                "Berawal dari tanah yang diwakafkan dan dua ruang kelas, MIM PK Wirogunan terus berkembang "
                "dengan tujuan mewujudkan generasi yang Islami, cerdas, dan mandiri."
            ),
            "visi": "Terwujudnya generasi idaman yaitu\nIslami, cerdas, mandiri.",
            "misi": (
                "Menyiapkan generasi mandiri yang unggul di bidang dunia dan agama.\n"
                "Mewujudkan sumber daya manusia yang berprestasi sesuai dengan perkembangan zaman.\n"
                "Menumbuhkan penghayatan dan pemahaman ajaran agama yang sesuai dengan Al-Qur'an dan "
                "Sunnah sehingga terbentuk iman dan akhlak yang mulia.\n"
                "Menciptakan sekolah yang bersih, rapi, dan Islami."
            ),
            "alamat": "Kranggan Kulon, Wirogunan, Kartasura, Sukoharjo",
            "email": "mimpkwirogunan@gmail.com",
            "jam_layanan": "Senin–Kamis, 07.00–15.00 WIB",
            **PROFIL_PUBLIK,
        })
        grup, dibuat = Group.objects.get_or_create(name="Pengurus Madrasah")
        if profil_baru and dibuat:
            lengkapi_data_awal(profil)
            call_command("seed_berita", stdout=self.stdout)
        if dibuat:
            codenames = [
                f"{aksi}_{model}"
                for model in ("berita", "prestasi", "agenda")
                for aksi in ("view", "add", "change", "delete")
            ] + ["kelola_spmb", "view_pesan", "change_pesan"]
            grup.permissions.set(Permission.objects.filter(
                content_type__app_label="website", codename__in=codenames,
            ))
        self.stdout.write(self.style.SUCCESS("Profil dan grup dasar CMS siap."))
