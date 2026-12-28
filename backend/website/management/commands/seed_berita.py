from datetime import datetime, timezone

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from website.models import Berita


SUMBER = "\n\nSumber: Instagram resmi MIM PK Wirogunan\nhttps://www.instagram.com/mimpkwirogunan/"
BERITA_WIROGUNAN = (
    {
        "slug": "wawancara-tes-calon-murid-baru-2027-2028",
        "judul": "Wawancara dan Tes Calon Murid Baru Tahun Ajaran 2027/2028",
        "ringkasan": "MIM PK Wirogunan melaksanakan wawancara dan tes calon murid baru.",
        "isi": (
            "Pada Minggu, 29 November 2026, MIM PK Wirogunan melaksanakan kegiatan wawancara dan tes calon "
            "murid baru tahun ajaran 2027/2028. Tahapan kegiatan meliputi wawancara orang tua, tes akademik "
            "anak, dan tes kemandirian anak. Kegiatan berlangsung lancar, tertib, dan penuh semangat."
        ),
        "tanggal_terbit": datetime(2026, 11, 29, 17, tzinfo=timezone.utc),
        "sampul": "berita-ppdb.png",
    },
    {
        "slug": "asesmen-sumatif-akhir-semester-gasal-2026",
        "judul": "Asesmen Sumatif Akhir Semester Gasal 2026/2027",
        "ringkasan": "Madrasah memberikan semangat kepada peserta didik dalam menempuh asesmen akhir semester.",
        "isi": (
            "MIM PK Wirogunan menyampaikan dukungan kepada seluruh peserta didik dalam menempuh Asesmen "
            "Sumatif Akhir Semester Gasal tahun ajaran 2026/2027. Peserta didik diharapkan mengikuti ujian "
            "dengan penuh semangat, kejujuran, dan tanggung jawab."
        ),
        "tanggal_terbit": datetime(2026, 11, 25, 17, tzinfo=timezone.utc),
        "sampul": "berita-asas.png",
    },
    {
        "slug": "milad-muhammadiyah-ke-114",
        "judul": "Peringatan Milad Muhammadiyah ke-114",
        "ringkasan": "MIM PK Wirogunan memperingati Milad Muhammadiyah dengan tema Bersama Satukan Bangsa.",
        "isi": (
            "MIM PK Wirogunan menyampaikan ucapan selamat atas Milad Muhammadiyah ke-114 yang diperingati pada "
            "18 November 2026. Dengan tema Bersama Satukan Bangsa, peringatan ini menjadi momentum untuk terus "
            "memberikan manfaat bagi umat, bangsa, dan kemanusiaan."
        ),
        "tanggal_terbit": datetime(2026, 11, 23, 17, tzinfo=timezone.utc),
        "sampul": "berita-milad.png",
    },
)


class Command(BaseCommand):
    help = "Tambahkan tiga berita awal MIM PK Wirogunan yang slug-nya belum tersedia."

    @transaction.atomic
    def handle(self, *args, **options):
        dibuat = 0
        aset = settings.BASE_DIR / "seed-assets"
        if not aset.is_dir():
            aset = settings.BASE_DIR.parent / "frontend" / "public"

        for berita in BERITA_WIROGUNAN:
            slug = berita["slug"]
            if Berita.objects.filter(slug=slug).exists():
                continue
            sampul = aset / berita["sampul"]
            if not sampul.is_file():
                raise CommandError(f"Sampul berita awal tidak ditemukan: {sampul.name}")
            with sampul.open("rb") as file:
                _, baru = Berita.objects.get_or_create(slug=slug, defaults={
                    "judul": berita["judul"],
                    "ringkasan": berita["ringkasan"],
                    "isi": berita["isi"] + SUMBER,
                    "tanggal_terbit": berita["tanggal_terbit"],
                    "status": "terbit",
                    "gambar_sampul": File(file, name=sampul.name),
                })
            dibuat += baru
        self.stdout.write(self.style.SUCCESS(f"Berita awal ditambahkan: {dibuat}."))
