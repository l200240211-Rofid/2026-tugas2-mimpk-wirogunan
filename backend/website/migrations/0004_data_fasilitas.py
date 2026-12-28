from django.db import migrations


def tambah_fasilitas_awal(apps, schema_editor):
    Fasilitas = apps.get_model("website", "Fasilitas")
    sumber = "https://eprints.ums.ac.id/98423/1/naspub.pdf#page=8"
    # Publikasi UMS mendokumentasikan fasilitas ini pada penelitiannya.
    # Spesifikasi yang belum terkonfirmasi untuk kondisi saat ini dibiarkan kosong.
    daftar = [
        ("ruang-kelas", "Ruang Kelas", "Ruang belajar untuk kegiatan pembelajaran siswa."),
        ("perpustakaan", "Perpustakaan", "Ruang untuk membaca dan mengakses bahan bacaan."),
        (
            "laboratorium-komputer",
            "Laboratorium Komputer",
            "Ruang untuk kegiatan pembelajaran yang menggunakan komputer.",
        ),
        ("masjid", "Masjid", "Tempat ibadah di lingkungan sekolah."),
        ("ruang-uks", "Ruang UKS", "Ruang untuk kegiatan Usaha Kesehatan Sekolah."),
        ("aula-sekolah", "Aula Sekolah", "Ruang untuk kegiatan bersama warga sekolah."),
    ]

    fasilitas = Fasilitas.objects.using(schema_editor.connection.alias)
    for urutan, (slug, nama, deskripsi) in enumerate(daftar, start=1):
        fasilitas.get_or_create(
            slug=slug,
            defaults={
                "nama": nama,
                "deskripsi": deskripsi,
                "sumber": sumber,
                "urutan": urutan,
            },
        )


class Migration(migrations.Migration):
    dependencies = [("website", "0003_fasilitas")]

    operations = [
        migrations.RunPython(tambah_fasilitas_awal, migrations.RunPython.noop),
    ]
