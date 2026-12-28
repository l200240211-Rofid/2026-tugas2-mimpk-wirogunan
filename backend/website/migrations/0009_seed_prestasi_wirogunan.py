from datetime import date

from django.db import migrations


SUMBER_LAMA = "https://sditmuhalkautsar.sch.id/prestasi-siswa/"
SUMBER_WIROGUNAN = "https://www.instagram.com/mimpkwirogunan/"

DATA_PRESTASI = (
    (
        "kurva-2026",
        {
            "judul": "Olimpiade KURVA Bidang Sains",
            "peringkat": "Juara 2 dan Juara 3",
            "tingkat": "Kabupaten",
            "tanggal": date(2026, 11, 25),
            "jenis_tanggal": "publikasi",
            "poster_publik": "prestasi-kurva.png",
            "deskripsi": (
                "Adzkia Shafira Kamilatunnisa meraih Juara 2.\n"
                "Raline Shareena Nathania meraih Juara 3.\n\n"
                "Keduanya lolos Grand Final tingkat kabupaten."
            ),
        },
    ),
    (
        "kmsi-2026",
        {
            "judul": "Kompetisi Matematika, Sains, dan Bahasa Inggris (KMSI)",
            "peringkat": "Juara 3 Matematika dan Juara 2 Sains",
            "tingkat": "Provinsi Jawa Tengah",
            "tanggal": date(2026, 11, 8),
            "poster_publik": "prestasi-kmsi.png",
            "deskripsi": (
                "Pipit Anggraini meraih Juara 3 Matematika.\n"
                "M. Zulfikar Arqam meraih Juara 2 Sains."
            ),
        },
    ),
    (
        "olimpiade-pelajar-2026",
        {
            "judul": "Olimpiade Pelajar",
            "peringkat": "Juara 1 Bahasa Indonesia, Juara 1 Sains, dan Juara 3 Matematika",
            "tanggal": date(2026, 11, 7),
            "poster_publik": "prestasi-olimpiade-pelajar.png",
            "deskripsi": (
                "Raline Shareena Nathania meraih Juara 1 Bahasa Indonesia dan Juara 1 Sains.\n"
                "Ravindra Shafy Nararya meraih Juara 3 Matematika."
            ),
        },
    ),
    (
        "obor-langit-2026",
        {
            "judul": "Olimpiade Obor Langit Bidang Sains",
            "peringkat": "Lolos Grand Final",
            "tingkat": "Kabupaten",
            "tanggal": date(2026, 11, 12),
            "jenis_tanggal": "publikasi",
            "poster_publik": "prestasi-obor-langit.png",
            "deskripsi": (
                "Raline Shareena Nathania lolos Grand Final bidang Sains tingkat kabupaten."
            ),
        },
    ),
    (
        "osmjt-2026",
        {
            "judul": "Olimpiade Sains Muhammadiyah se-Jawa Tengah (OSMJT)",
            "peringkat": "15 Besar Kabupaten Sukoharjo",
            "tingkat": "Jawa Tengah",
            "tanggal": date(2026, 9, 30),
            "jenis_tanggal": "publikasi",
            "poster_publik": "prestasi-osmjt.png",
            "deskripsi": "Muhammad Zulfikar A. meraih peringkat 15 Besar Kabupaten Sukoharjo bidang IPA Terintegrasi.",
        },
    ),
    (
        "tapak-suci-2025",
        {
            "judul": "Kejuaraan Daerah Tapak Suci",
            "peringkat": "3 emas, 3 perak, dan 4 perunggu",
            "kategori": "nonakademik",
            "tanggal": date(2025, 12, 22),
            "tanggal_selesai": date(2025, 12, 23),
            "poster_publik": "prestasi-tapak-suci.png",
            "deskripsi": "MIM PK Wirogunan meraih 3 medali emas, 3 medali perak, dan 4 medali perunggu.",
        },
    ),
    (
        "massa-olympiad-2025",
        {
            "judul": "MASSA Olympiad 7.0",
            "peringkat": "Juara 1 IPA",
            "tingkat": "Nasional",
            "tanggal": date(2025, 11, 4),
            "jenis_tanggal": "publikasi",
            "poster_publik": "prestasi-massa.png",
            "deskripsi": "Fathan Almaisan Zhafar meraih Juara 1 IPA tingkat nasional.",
        },
    ),
)



def isi_prestasi(daftar):
    diarsipkan = daftar.filter(sumber=SUMBER_LAMA, diarsipkan=False).update(diarsipkan=True)

    dibuat = 0
    for kode, data in DATA_PRESTASI:
        _, baru = daftar.get_or_create(
            kode_data=kode,
            defaults={"sumber": SUMBER_WIROGUNAN, "kategori": "akademik", **data},
        )
        dibuat += baru

    return dibuat, diarsipkan


def migrasikan_prestasi(apps, schema_editor):
    prestasi = apps.get_model("website", "Prestasi")
    isi_prestasi(prestasi.objects.using(schema_editor.connection.alias))


class Migration(migrations.Migration):
    dependencies = [("website", "0008_prestasi_wirogunan")]

    operations = [migrations.RunPython(migrasikan_prestasi)]
